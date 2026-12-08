"""
M7/M8/M9 (Angelo) · U-Net residual sobre el ridge M1.
====================================================
Entrada (por hora, mapa 70×35): features de datos.pedir() normalizadas con el train del fold
(v0 del plan: GFS t−2..t+2 + altura + sen/cos de la hora). Opcional: predicción del ridge, coordenadas
y features de M8 (dem_desc, secuencia_dia, viento_relieve, dem_abrigo).
Salida: residuo sobre el ridge (4 canales, unidades físicas). Predicción = ridge + U-Net.
Arquitectura: U-Net chica con bloques residuales (Höhlein DeepRU + VDSR/EDSR); última capa en cero,
así que al empezar la red reproduce exactamente al ridge.
Pérdida alineada con la métrica: Σ_v RMSE_v(batch)/c_v.
Entrena con las 24 horas del train (ridge de 24 h, oof/ridge_M1_24h.npz) y se evalúa SOLO en las
horas oficiales del val. Épocas fijas, elegidas por la CV (igual que las iteraciones del LightGBM).

Uso:
    python experiments/m7_unet_residual.py                       # CV F1–F3 (v0)
    python experiments/m7_unet_residual.py --feats gfs_ventana,dem,hora,dem_desc --ridge-in --coords
    python experiments/m7_unet_residual.py --final --semillas 0,1,2   # + test y pesos en models/
"""
import argparse
import os
import sys
import time

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

RIDGE24 = os.path.join(AQUI, "oof", "ridge_M1_24h.npz")
DEV = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
CONST = torch.tensor(D.CONST, dtype=torch.float32)
MASCARA_VARS = torch.ones(4)          # --vars U,V entrena un especialista (las demás variables no cuentan)
RIDGE_EXTRA = []                       # it. 139: otras bases de 24 h como canales de entrada (normalizadas con su train)
VAPOR = False                          # it. 132: el canal 0 se entrena como presión de vapor e = RH·es(T)/100 (hPa)


def es_hpa(T):
    """Presión de vapor de saturación (hPa) con T en K (Bolton 1980)."""
    return 6.112 * np.exp(17.67 * (T - 273.15) / (T - 29.65))


def a_rh(P):
    """it. 132: (…, 4) con e en el canal 0 → RH con la T del canal 1."""
    if VAPOR:
        P = P.copy(); P[..., 0] = 100.0 * P[..., 0] / es_hpa(P[..., 1].astype(np.float64))
    return P
MASCARA_PX = None                     # --zona oeste: especialista por zona (la pérdida solo cuenta esos píxeles)


# ----------------------------------------------------------------------------- red
class Bloque(nn.Module):
    def __init__(self, c, drop=0.0):
        super().__init__()
        self.f = nn.Sequential(nn.Conv2d(c, c, 3, padding=1), nn.GroupNorm(8, c), nn.GELU(),
                               nn.Dropout2d(drop), nn.Conv2d(c, c, 3, padding=1), nn.GroupNorm(8, c))

    def forward(self, x):
        return F.gelu(x + self.f(x))


class AtencionCuello(nn.Module):
    """A1 (apuesta): n bloques de autoatención sobre los tokens del cuello (18×10). Entra con una escala que empieza en 0:
    al inicio la red es la U-Net normal. Ve todo el dominio a la vez (SwinIR, Liang et al. 2021; TerraWind, Lian 2024)."""
    def __init__(self, c, n=2, cabezas=4, drop=0.1, tokens=18 * 10):
        super().__init__()
        self.pos = nn.Parameter(torch.zeros(1, tokens, c))
        self.capas = nn.ModuleList([nn.TransformerEncoderLayer(c, cabezas, 2 * c, drop, activation="gelu",
                                                               batch_first=True, norm_first=True) for _ in range(n)])
        self.escala = nn.Parameter(torch.zeros(1))

    def forward(self, c):
        B, C, H, W = c.shape
        t = c.flatten(2).transpose(1, 2) + self.pos[:, :H * W]
        for capa in self.capas:
            t = capa(t)
        return c + self.escala * (t.transpose(1, 2).reshape(B, C, H, W) - c)


class InvGrad(torch.autograd.Function):
    """Inversión de gradiente (Ganin y Lempitsky 2015): identidad hacia adelante, −λ·gradiente hacia atrás."""
    @staticmethod
    def forward(ctx, x, lam):
        ctx.lam = lam
        return x.view_as(x)

    @staticmethod
    def backward(ctx, g):
        return -ctx.lam * g, None


class CabezaLocal(nn.Module):
    """It. 62: capa localmente conectada. Por píxel y variable, combinación lineal propia de cada píxel de las k×k celdas
    GFS vecinas de esa variable en todos los lags (g: (b, 4·L, 17, 13), canal = lag·4 + variable). Empieza en cero.
    It. 70: k < 0 → cruzada: cada variable de salida usa las |k|×|k| celdas de las 4 variables (U desde V, T desde RH...)."""
    def __init__(self, k, c_gfs17):
        super().__init__()
        self.cruzada, k = k < 0, abs(k)
        self.register_buffer("idx", torch.from_numpy(indices_vecinos(k)))           # (2450, k²)
        forma = (4, c_gfs17 // 4, 4, 70 * 35, k * k) if self.cruzada else (4, c_gfs17 // 4, 70 * 35, k * k)
        self.w = nn.Parameter(torch.zeros(forma))

    def forward(self, g):
        nb = g.flatten(2)[:, :, self.idx]                       # (b, 4·L, 2450, k²)
        nb = nb.view(nb.shape[0], -1, 4, *nb.shape[2:])         # (b, L, 4, 2450, k²)
        ec = "blupk,vlupk->bvp" if self.cruzada else "blvpk,vlpk->bvp"
        return torch.einsum(ec, nb, self.w).view(nb.shape[0], 4, 70, 35)


class UNet(nn.Module):
    def __init__(self, cin, base=48, drop=0.1, n_glob=0, n_static=0, n_gfs17=0, c_gfs17=20, n_atencion=0, n_aux=0,
                 film_hora=None, dann=False, lc=0):
        super().__init__()
        c1, c2, c3 = base, 2 * base, 4 * base
        # it. 62: cabeza lineal local (localmente conectada): a la salida se suma, por píxel y variable, una combinación
        # lineal PROPIA de cada píxel de las lc×lc celdas GFS vecinas de esa variable en todos los lags. Es la capacidad
        # que le falta a la U-Net para el interpolador del WPS (a las 00 UTC el núcleo lineal le gana: U 0.13 vs 0.26).
        self.lc = CabezaLocal(lc, c_gfs17) if lc else None
        # FiLM con la hora del día (papers_2026 D.3; Perez et al. 2018): γ, β para cada nivel del codificador a partir de
        # sen/cos de la hora UTC (canales constantes de la entrada, posiciones film_hora). Nunca el día del año: el test
        # (jul–ago) queda fuera del rango del train. Última capa en cero: al empezar es la U-Net normal.
        self.i_hora = list(film_hora) if film_hora else None
        if self.i_hora:
            self.cs = (c1, c2, c3)
            self.film = nn.Sequential(nn.Linear(2, 64), nn.GELU(), nn.Linear(64, 2 * (c1 + c2 + c3)))
            nn.init.zeros_(self.film[-1].weight); nn.init.zeros_(self.film[-1].bias)
        # DANN (Ganin et al. 2016; Wang, Yadav y Ganguly 2026): clasificador de dominio sobre el cuello promediado.
        # LayerNorm a la entrada: sin ella, la inversión de gradiente infla la magnitud de las features, el clasificador
        # queda muy seguro y equivocado (pérdida 15–25 en la prueba de humo) y ese término domina el recorte del gradiente.
        self.dom = nn.Sequential(nn.LayerNorm(c3), nn.Linear(c3, 64), nn.GELU(), nn.Linear(64, 1)) if dann else None
        # mapa estático aprendido (C4): n_static canales propios de cada píxel, empiezan en cero
        self.static = nn.Parameter(torch.zeros(1, n_static, 70, 35)) if n_static else None
        cin = cin + n_static
        # B3: codificador convolucional sobre el GFS completo 17×13 (incluye el margen fuera del dominio WRF);
        # sus mapas se llevan a 70×35 con la misma interpolación bilineal de datos.gfs_interp (matriz fija)
        self.enc17 = None
        if n_gfs17:
            self.enc17 = nn.Sequential(nn.Conv2d(c_gfs17, 32, 3, padding=1), nn.GELU(),
                                       nn.Conv2d(32, 32, 3, padding=1), nn.GELU(), nn.Conv2d(32, n_gfs17, 1))
            self.register_buffer("M17", torch.from_numpy(matriz_interp()))      # (221, 2450)
            cin = cin + n_gfs17
        # rama global (opcional): GFS completo 17×13 (con el margen alrededor del dominio) -> FiLM
        self.glob = None
        if n_glob:
            self.glob = nn.Sequential(nn.Flatten(), nn.Dropout(0.2), nn.Linear(n_glob, 256), nn.GELU(),
                                      nn.Linear(256, 2 * c3))
            nn.init.zeros_(self.glob[-1].weight); nn.init.zeros_(self.glob[-1].bias)
        self.ent = nn.Conv2d(cin, c1, 3, padding=1)
        self.e1 = nn.Sequential(Bloque(c1), Bloque(c1))
        self.b1 = nn.Conv2d(c1, c2, 3, stride=2, padding=1)
        self.e2 = nn.Sequential(Bloque(c2), Bloque(c2))
        self.b2 = nn.Conv2d(c2, c3, 3, stride=2, padding=1)
        self.e3 = nn.Sequential(Bloque(c3, drop), Bloque(c3, drop), Bloque(c3, drop))
        self.s2 = nn.ConvTranspose2d(c3, c2, 2, stride=2)
        self.d2 = nn.Sequential(nn.Conv2d(2 * c2, c2, 1), Bloque(c2), Bloque(c2))
        self.s1 = nn.ConvTranspose2d(c2, c1, 2, stride=2)
        self.d1 = nn.Sequential(nn.Conv2d(2 * c1, c1, 1), Bloque(c1), Bloque(c1))
        self.sal = nn.Conv2d(c1, 4 + n_aux, 1)              # A (plan v6): canales extra = tareas auxiliares
        nn.init.zeros_(self.sal.weight); nn.init.zeros_(self.sal.bias)
        self.att = AtencionCuello(c3, n_atencion) if n_atencion else None

    def forward(self, x, g=None, con_cuello=False):          # x: (b, c, 70, 35); g: (b, 20, 17, 13)
        a, b, c = self.codificar(x, g)
        c = self.e3(c)
        if self.att is not None:
            c = self.att(c)
        o = self.decodificar(a, b, c)
        if self.lc is not None:
            o = torch.cat([o[:, :4] + self.lc(g), o[:, 4:]], 1)
        return (o, c) if con_cuello else o                  # DANN: además el cuello (b, c3, 18, 10)

    def cuello(self, x, g=None):
        """Solo el codificador y el cuello (DANN: features del dominio objetivo, sin decodificar)."""
        _, _, c = self.codificar(x, g)
        c = self.e3(c)
        return self.att(c) if self.att is not None else c

    @staticmethod
    def _film(t, f):
        gam, bet = f.chunk(2, 1)
        return t * (1 + gam[..., None, None]) + bet[..., None, None]

    def codificar(self, x, g=None):
        fh = None
        if self.i_hora:                                     # sen/cos de la hora: iguales en todo el mapa
            fh = self.film(x[:, self.i_hora, 0, 0].float()).split([2 * c for c in self.cs], 1)
        if self.enc17 is not None:
            z = self.enc17(g)                                   # (b, n, 17, 13)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x = F.pad(x, (0, 5, 0, 2), mode="replicate")        # -> 72 × 40 (divisible por 4)
        a = self.e1(self.ent(x))
        if fh is not None:
            a = self._film(a, fh[0])
        b = self.e2(self.b1(a))
        if fh is not None:
            b = self._film(b, fh[1])
        c = self.b2(b)
        if fh is not None:
            c = self._film(c, fh[2])
        if self.glob is not None:
            gam, bet = self.glob(g).chunk(2, 1)
            c = c * (1 + gam[..., None, None]) + bet[..., None, None]
        return a, b, c

    def decodificar(self, a, b, c):
        b = self.d2(torch.cat([self.s2(c), b], 1))
        a = self.d1(torch.cat([self.s1(b), a], 1))
        return self.sal(a)[..., :70, :35]


RESNET_URL = {18: "https://download.pytorch.org/models/resnet18-f37072fd.pth",     # pesos públicos de torchvision
              34: "https://download.pytorch.org/models/resnet34-b627a593.pth",     # (ImageNet-1k)
              50: "https://download.pytorch.org/models/resnet50-0676ba61.pth"}     # it. 229: ResNet-50 V1
RESNET_URL[121] = "https://download.pytorch.org/models/densenet121-a639ec97.pth"     # it. 253: DenseNet-121 (torchvision)
HF = "https://huggingface.co/timm/resnet{p}.{r}/resolve/main/pytorch_model.bin"
RESNET_OTROS = {"a1": "a1_in1k", "gluon": "gluon_in1k", "swsl": "fb_swsl_ig1b_ft_in1k"}   # it. 248: pesos públicos de timm


class _BloqueRes(nn.Module):
    """BasicBlock de torchvision (mismos nombres de pesos) con GroupNorm(32) en lugar de BatchNorm."""
    def __init__(self, cin, c, stride):
        super().__init__()
        self.conv1 = nn.Conv2d(cin, c, 3, stride, 1, bias=False); self.bn1 = nn.GroupNorm(32, c)
        self.conv2 = nn.Conv2d(c, c, 3, 1, 1, bias=False); self.bn2 = nn.GroupNorm(32, c)
        self.downsample = (nn.Sequential(nn.Conv2d(cin, c, 1, stride, bias=False), nn.GroupNorm(32, c))
                           if (stride != 1 or cin != c) else None)

    def forward(self, x):
        y = self.bn2(self.conv2(F.relu(self.bn1(self.conv1(x)))))
        return F.relu(y + (x if self.downsample is None else self.downsample(x)))


class _BloqueBot(nn.Module):
    """It. 229 · Bottleneck de torchvision (ResNet-50; stride en la 3×3, mismos nombres de pesos) con GroupNorm(32)."""
    def __init__(self, cin, c, stride):
        super().__init__()
        co = 4 * c
        self.conv1 = nn.Conv2d(cin, c, 1, bias=False); self.bn1 = nn.GroupNorm(32, c)
        self.conv2 = nn.Conv2d(c, c, 3, stride, 1, bias=False); self.bn2 = nn.GroupNorm(32, c)
        self.conv3 = nn.Conv2d(c, co, 1, bias=False); self.bn3 = nn.GroupNorm(32, co)
        self.downsample = (nn.Sequential(nn.Conv2d(cin, co, 1, stride, bias=False), nn.GroupNorm(32, co))
                           if (stride != 1 or cin != co) else None)

    def forward(self, x):
        y = F.relu(self.bn1(self.conv1(x)))
        y = self.bn3(self.conv3(F.relu(self.bn2(self.conv2(y)))))
        return F.relu(y + (x if self.downsample is None else self.downsample(x)))


class _CapaDensa(nn.Module):
    """It. 253 · _DenseLayer de torchvision (norm1, conv1 1×1, norm2, conv2 3×3; mismos nombres) con GroupNorm(32);
    devuelve la entrada concatenada con los k mapas nuevos (así un nn.Sequential reproduce el bloque denso)."""
    def __init__(self, cin, k=32, bn=4):
        super().__init__()
        self.norm1 = nn.GroupNorm(32, cin); self.conv1 = nn.Conv2d(cin, bn * k, 1, bias=False)
        self.norm2 = nn.GroupNorm(32, bn * k); self.conv2 = nn.Conv2d(bn * k, k, 3, 1, 1, bias=False)

    def forward(self, x):
        return torch.cat([x, self.conv2(F.relu(self.norm2(self.conv1(F.relu(self.norm1(x))))))], 1)


def _densenet121():
    """Codificador DenseNet-121 (bloques 6/12/24/16, k = 32) con los nombres de torchvision bajo `features.`."""
    from collections import OrderedDict
    f, c = OrderedDict(conv0=nn.Conv2d(3, 64, 7, 2, 3, bias=False), norm0=nn.GroupNorm(32, 64)), 64
    for i, n in enumerate((6, 12, 24, 16), 1):
        f[f"denseblock{i}"] = nn.Sequential(OrderedDict((f"denselayer{j + 1}", _CapaDensa(c + 32 * j)) for j in range(n)))
        c += 32 * n
        if i < 4:
            f[f"transition{i}"] = nn.Sequential(OrderedDict(norm=nn.GroupNorm(32, c), relu=nn.ReLU(),
                                                            conv=nn.Conv2d(c, c // 2, 1, bias=False), pool=nn.AvgPool2d(2)))
            c //= 2
    f["norm5"] = nn.GroupNorm(32, c)
    return nn.ModuleDict(f)


class UNetResNet(nn.Module):
    """It. 217: U-Net con codificador ResNet-18/34 preentrenado en ImageNet (pesos públicos de torchvision, descargados
    con torch.hub; la organización autorizó partir de modelos públicos el 7-12; el ajuste usa solo la data oficial).
    - BatchNorm → GroupNorm(32) con el γ, β preentrenados: la EMA del entrenamiento no promedia buffers y GroupNorm no
      depende del lote.
    - La primera convolución (3 canales RGB) se adapta a `cin` canales como timm: se repiten los pesos y se escalan 3/cin.
    - La entrada (70×35 → 72×40) se duplica en resolución (bilineal): la primera capa (stride 2) queda a 3 km.
    - Decodificador U-Net con GroupNorm y GELU; una última etapa a resolución nativa con la entrada sin procesar.
      Salida lineal iniciada en cero (al empezar copia la base, como la U-Net de t3c)."""
    def __init__(self, cin, prof=34, preentrenado=True, drop=0.1, n_static=0, n_gfs17=0, c_gfs17=20, n_aux=0,
                 dann=False, lc=0, escala=2, pesos="tv", dec_tipo="unet", **_):
        super().__init__()
        self.escala = escala                       # it. 234: 2 = entrada duplicada (1.ª capa a 3 km); 1 = sin duplicar (6 km)
        capas = {18: (2, 2, 2, 2), 34: (3, 4, 6, 3), 50: (3, 4, 6, 3), 121: None}[prof]
        e, B = (4, _BloqueBot) if prof >= 50 else (1, _BloqueRes)                  # expansión de canales (ResNet-50)
        self.lc = CabezaLocal(lc, c_gfs17) if lc else None
        self.static = nn.Parameter(torch.zeros(1, n_static, 70, 35)) if n_static else None
        cin = cin + n_static
        self.enc17 = None
        if n_gfs17:
            self.enc17 = nn.Sequential(nn.Conv2d(c_gfs17, 32, 3, padding=1), nn.GELU(),
                                       nn.Conv2d(32, 32, 3, padding=1), nn.GELU(), nn.Conv2d(32, n_gfs17, 1))
            self.register_buffer("M17", torch.from_numpy(matriz_interp()))
            cin = cin + n_gfs17
        self.densa = prof == 121                  # it. 253: codificador DenseNet-121 en lugar de las capas ResNet
        if self.densa:
            self.features = _densenet121()
            self.features["conv0"] = nn.Conv2d(cin, 64, 7, 2, 3, bias=False)
            ch = (256, 512, 1024, 1024)                                               # s2, s3, s4, cuello
            self.enc_nombres = ("features.",)
        else:
            self.conv1 = nn.Conv2d(cin, 64, 7, 2, 3, bias=False); self.bn1 = nn.GroupNorm(32, 64)
            hacer = lambda ci, c, n, s: nn.Sequential(B(ci, c, s), *[B(c * e, c, 1) for _ in range(n - 1)])
            self.layer1, self.layer2 = hacer(64, 64, capas[0], 1), hacer(64 * e, 128, capas[1], 2)
            self.layer3, self.layer4 = hacer(128 * e, 256, capas[2], 2), hacer(256 * e, 512, capas[3], 2)
            ch = (64 * e, 128 * e, 256 * e, 512 * e)
            self.enc_nombres = ("conv1.", "bn1.", "layer1.", "layer2.", "layer3.", "layer4.")
        self.drop = nn.Dropout2d(drop)
        self.dom = nn.Sequential(nn.LayerNorm(ch[3]), nn.Linear(ch[3], 64), nn.GELU(), nn.Linear(64, 1)) if dann else None
        dec = lambda ci, co: nn.Sequential(nn.Conv2d(ci, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU(),
                                           nn.Conv2d(co, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU())
        self.fpn = dec_tipo == "fpn"             # it. 256: decodificador FPN (Lin et al. 2017): suma de arriba hacia abajo
        if self.fpn:
            self.lat = nn.ModuleList([nn.Conv2d(c, 128, 1) for c in (64,) + tuple(ch)])          # s1, s2, s3, s4, cuello
            self.suav = nn.ModuleList([nn.Sequential(nn.Conv2d(128, 64, 3, padding=1), nn.GroupNorm(8, 64), nn.GELU())
                                       for _ in range(5)])
            self.d0 = dec(5 * 64 + cin, 64)
        else:
            self.d4, self.d3 = dec(ch[3] + ch[2], 256), dec(256 + ch[1], 128)
            self.d2, self.d1, self.d0 = dec(128 + ch[0], 64), dec(64 + 64, 64), dec(64 + cin, 64)
        self.sal = nn.Conv2d(64, 4 + n_aux, 1)
        nn.init.zeros_(self.sal.weight); nn.init.zeros_(self.sal.bias)
        if preentrenado and self.densa:
            import re
            sd = torch.hub.load_state_dict_from_url(RESNET_URL[121], map_location="cpu", progress=False)
            pat = re.compile(r"^(.*denselayer\d+\.(?:norm|relu|conv))\.((?:[12])\.(?:weight|bias|running_mean|running_var))$")
            sd = {(pat.sub(r"\1\2", k)): v for k, v in sd.items()}                  # nombres viejos (norm.1 → norm1)
            sd = {k: v for k, v in sd.items() if k.startswith("features.") and "running_" not in k and "num_batches" not in k}
            w = sd["features.conv0.weight"]
            sd["features.conv0.weight"] = w.repeat(1, int(np.ceil(cin / 3)), 1, 1)[:, :cin] * (3 / cin)
            falta, sobra = self.load_state_dict(sd, strict=False)
            assert not sobra and all(not k.startswith(self.enc_nombres) for k in falta), (sobra, falta)
        elif preentrenado:
            if pesos == "tv":
                sd = torch.hub.load_state_dict_from_url(RESNET_URL[prof], map_location="cpu", progress=False)
            else:                                    # it. 248: otra receta de preentreno (timm), mismos nombres de pesos
                sd = torch.hub.load_state_dict_from_url(HF.format(p=prof, r=RESNET_OTROS[pesos]), map_location="cpu",
                                                        progress=False, file_name=f"timm_resnet{prof}_{pesos}.bin")
            sd = {k: v for k, v in sd.items() if not (k.startswith("fc.") or "running_" in k or "num_batches" in k)}
            w = sd["conv1.weight"]                                                   # (64, 3, 7, 7)
            sd["conv1.weight"] = w.repeat(1, int(np.ceil(cin / 3)), 1, 1)[:, :cin] * (3 / cin)
            falta, sobra = self.load_state_dict(sd, strict=False)
            assert not sobra and all(not k.startswith(self.enc_nombres) for k in falta), (sobra, falta)

    def grupos_lr(self, lr, f_enc):
        """Tasa del codificador preentrenado = f_enc · lr; el resto (decodificador, enc17, DANN) = lr."""
        enc = [p for n, p in self.named_parameters() if n.startswith(self.enc_nombres)]
        resto = [p for n, p in self.named_parameters() if not n.startswith(self.enc_nombres)]
        return [{"params": enc, "lr": lr * f_enc}, {"params": resto, "lr": lr}]

    def codificar(self, x, g=None):
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x0 = F.pad(x, (0, 5, 0, 2), mode="replicate")                               # 72 × 40
        xe = x0 if self.escala == 1 else F.interpolate(x0, scale_factor=self.escala, mode="bilinear", align_corners=False)
        if self.densa:                                                               # it. 253: DenseNet-121
            f = self.features
            s1 = F.relu(f["norm0"](f["conv0"](xe)))
            s2 = f["denseblock1"](F.max_pool2d(s1, 3, 2, 1))                         # 36 × 20, 256
            s3 = f["denseblock2"](f["transition1"](s2))                              # 18 × 10, 512
            s4 = f["denseblock3"](f["transition2"](s3))                              # 9 × 5, 1024
            return x0, s1, s2, s3, s4, self.drop(F.relu(f["norm5"](f["denseblock4"](f["transition3"](s4)))))
        s1 = F.relu(self.bn1(self.conv1(xe)))
        s2 = self.layer1(F.max_pool2d(s1, 3, 2, 1))                                 # 36 × 20
        s3 = self.layer2(s2)                                                         # 18 × 10
        s4 = self.layer3(s3)                                                         # 9 × 5
        return x0, s1, s2, s3, s4, self.drop(self.layer4(s4))                       # cuello 5 × 3

    def forward(self, x, g=None, con_cuello=False):
        x0, s1, s2, s3, s4, c = self.codificar(x, g)
        up = lambda t, ref: F.interpolate(t, size=ref.shape[-2:], mode="bilinear", align_corners=False)
        if self.fpn:                                                                 # it. 256
            fe = (s1, s2, s3, s4, c)
            q = self.lat[4](c); outs = [self.suav[4](q)]
            for k in (3, 2, 1, 0):
                q = up(q, fe[k]) + self.lat[k](fe[k]); outs.append(self.suav[k](q))
            d = torch.cat([up(t, x0) for t in outs], 1)
        else:
            d = self.d4(torch.cat([up(c, s4), s4], 1))
            d = self.d3(torch.cat([up(d, s3), s3], 1))
            d = self.d2(torch.cat([up(d, s2), s2], 1))
            d = self.d1(torch.cat([up(d, s1), s1], 1))
            d = d if d.shape[-2:] == x0.shape[-2:] else up(d, x0)                 # escala 1: s1 queda a 36 × 20
        o = self.sal(self.d0(torch.cat([d, x0], 1)))[..., :70, :35]
        if self.lc is not None:
            o = torch.cat([o[:, :4] + self.lc(g), o[:, 4:]], 1)
        return (o, c) if con_cuello else o

    def cuello(self, x, g=None):
        return self.codificar(x, g)[-1]


EDSR_URL = {"edsr": "https://cv.snu.ac.kr/research/EDSR/models/edsr_baseline_x2-1bc95232.pt",   # it. 272: ×2 (DIV2K)
            "edsr4": "https://cv.snu.ac.kr/research/EDSR/models/edsr_baseline_x4-6b446fab.pt",  # it. 274: ×4
            "dncnn": "https://github.com/cszn/KAIR/releases/download/v1.0/dncnn_color_blind.pth"}  # it. 280: DnCNN (KAIR)


class _BloqueEDSR(nn.Module):
    """ResBlock de EDSR (conv 3×3, ReLU, conv 3×3, sin normalización; nombres body.0 / body.2 del repo oficial)."""
    def __init__(self, c=64):
        super().__init__()
        self.body = nn.Sequential(nn.Conv2d(c, c, 3, padding=1), nn.ReLU(True), nn.Conv2d(c, c, 3, padding=1))

    def forward(self, x):
        return x + self.body(x)


class UNetEDSR(nn.Module):
    """It. 272: red de superresolución EDSR-baseline (Lim et al. 2017; pesos públicos ×2 entrenados en DIV2K) como
    extractor a resolución completa: cabeza 3×3 (adaptada a cin canales como la ResNet), 16 bloques residuales y la
    conv final del cuerpo con el atajo global de EDSR, todo a 70×35 (sin reducir el mapa, a diferencia de la U-Net y la
    ResNet). EDSR trabaja en la escala de píxeles 0–255: la entrada (normalizada, ~N(0,1)) se multiplica por 64 y los
    rasgos se dividen por 64 antes de la salida nueva (conv 3×3 + GELU + conv 1×1 iniciada en cero)."""
    def __init__(self, cin, preentrenado=True, drop=0.1, n_static=0, n_gfs17=0, c_gfs17=20, n_aux=0, dann=False,
                 lc=0, var="edsr", canales=64, bloques=16, **_):
        super().__init__()
        self.lc = CabezaLocal(lc, c_gfs17) if lc else None
        self.static = nn.Parameter(torch.zeros(1, n_static, 70, 35)) if n_static else None
        cin = cin + n_static
        self.enc17 = None
        if n_gfs17:
            self.enc17 = nn.Sequential(nn.Conv2d(c_gfs17, 32, 3, padding=1), nn.GELU(),
                                       nn.Conv2d(32, 32, 3, padding=1), nn.GELU(), nn.Conv2d(32, n_gfs17, 1))
            self.register_buffer("M17", torch.from_numpy(matriz_interp()))
            cin = cin + n_gfs17
        self.var = var
        if var == "dncnn":                      # it. 280: quitaruido DnCNN (Zhang et al. 2017), 19 conv 3×3 + ReLU sin BN
            self.head = nn.Sequential(nn.Conv2d(cin, 64, 3, padding=1), nn.ReLU(True))
            self.body = nn.Sequential(*[m for _ in range(18) for m in (nn.Conv2d(64, 64, 3, padding=1), nn.ReLU(True))])
        else:
            c = canales                         # it. 284–285: otra profundidad o anchura (solo sin preentreno)
            assert not preentrenado or (c, bloques) == (64, 16), "--sr-canales/--sr-bloques requieren --sin-preentreno"
            self.head = nn.Sequential(nn.Conv2d(cin, c, 3, padding=1))
            self.body = nn.Sequential(*[_BloqueEDSR(c) for _ in range(bloques)], nn.Conv2d(c, c, 3, padding=1))
        self.drop = nn.Dropout2d(drop)
        cf = canales if var != "dncnn" else 64
        self.dom = nn.Sequential(nn.LayerNorm(cf), nn.Linear(cf, 64), nn.GELU(), nn.Linear(64, 1)) if dann else None
        self.cola = nn.Sequential(nn.Conv2d(cf + cin, 64, 3, padding=1), nn.GroupNorm(8, 64), nn.GELU())
        self.sal = nn.Conv2d(64, 4 + n_aux, 1)
        nn.init.zeros_(self.sal.weight); nn.init.zeros_(self.sal.bias)
        self.enc_nombres = ("head.", "body.")
        if preentrenado:
            sd = torch.hub.load_state_dict_from_url(EDSR_URL[var], map_location="cpu", progress=False)
            if var == "dncnn":                  # model.0 → head.0; model.2..36 → body.0..34; se descarta la salida model.38
                sd = {("head.0." if int(k.split(".")[1]) == 0 else f"body.{int(k.split('.')[1]) - 2}.") + k.split(".")[2]: v
                      for k, v in sd.items() if int(k.split(".")[1]) <= 36}
            sd = {k: v for k, v in sd.items() if k.startswith(("head.", "body."))}
            w = sd["head.0.weight"]                                                  # (64, 3, 3, 3)
            sd["head.0.weight"] = w.repeat(1, int(np.ceil(cin / 3)), 1, 1)[:, :cin] * (3 / cin)
            falta, sobra = self.load_state_dict(sd, strict=False)
            assert not sobra and all(not k.startswith(self.enc_nombres) for k in falta), (sobra, falta)

    def grupos_lr(self, lr, f_enc):
        enc = [p for n, p in self.named_parameters() if n.startswith(self.enc_nombres)]
        resto = [p for n, p in self.named_parameters() if not n.startswith(self.enc_nombres)]
        return [{"params": enc, "lr": lr * f_enc}, {"params": resto, "lr": lr}]

    def codificar(self, x, g=None):
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        if self.var == "dncnn":                 # DnCNN trabaja con imágenes en [0, 1]
            return x, self.drop(self.body(self.head(x * 0.25 + 0.5)))
        h = self.head(x * 64.0)
        return x, self.drop((self.body(h) + h) / 64.0)

    def forward(self, x, g=None, con_cuello=False):
        x0, f = self.codificar(x, g)
        o = self.sal(self.cola(torch.cat([f, x0], 1)))
        if self.lc is not None:
            o = torch.cat([o[:, :4] + self.lc(g), o[:, 4:]], 1)
        return (o, f.mean((2, 3))) if con_cuello else o

    def cuello(self, x, g=None):
        return self.codificar(x, g)[1].mean((2, 3))


CONVNEXT_URL = {"t": "https://download.pytorch.org/models/convnext_tiny-983f1562.pth"}   # it. 235 (torchvision, ImageNet-1k)


class _LN2d(nn.LayerNorm):
    """LayerNorm2d de torchvision: normaliza los canales de un mapa (b, c, h, w)."""
    def forward(self, x):
        return F.layer_norm(x.permute(0, 2, 3, 1), self.normalized_shape, self.weight, self.bias, self.eps).permute(0, 3, 1, 2)


class _Permutar(nn.Module):
    def __init__(self, orden):
        super().__init__(); self.orden = orden

    def forward(self, x):
        return x.permute(*self.orden)


class _BloqueCNX(nn.Module):
    """CNBlock de torchvision (mismos nombres de pesos): convolución en profundidad 7×7, LayerNorm, MLP ×4 con GELU,
    escala por capa y profundidad estocástica por muestra."""
    def __init__(self, c, p_sd):
        super().__init__()
        self.block = nn.Sequential(nn.Conv2d(c, c, 7, padding=3, groups=c), _Permutar((0, 2, 3, 1)), nn.LayerNorm(c, eps=1e-6),
                                   nn.Linear(c, 4 * c), nn.GELU(), nn.Linear(4 * c, c), _Permutar((0, 3, 1, 2)))
        self.layer_scale = nn.Parameter(torch.ones(c, 1, 1) * 1e-6)
        self.p_sd = p_sd

    def forward(self, x):
        y = self.layer_scale * self.block(x)
        if self.training and self.p_sd > 0:
            m = torch.empty(x.shape[0], 1, 1, 1, device=x.device, dtype=y.dtype).bernoulli_(1 - self.p_sd)
            y = y * m / (1 - self.p_sd)
        return x + y


class UNetConvNeXt(nn.Module):
    """It. 235: U-Net con codificador ConvNeXt-Tiny preentrenado en ImageNet (pesos públicos de torchvision; la
    organización autorizó partir de modelos públicos el 7-12; el ajuste usa solo la data oficial). Otra familia que la
    ResNet (217, 225): núcleos 7×7 en profundidad, LayerNorm (sin BatchNorm: no hay que convertir nada) y MLP invertido.
    - La entrada (70×35 → 72×40) se agranda × escala (bilineal); el tallo 4×4/4 deja la 1.ª etapa a 6 km con escala 2.
    - Etapa nativa entrenable a 3 km (72×40) para el salto más fino; decodificador U-Net con GroupNorm y GELU.
    - El tallo (3 canales RGB) se adapta a `cin` canales como timm (pesos repetidos × 3/cin). Salida iniciada en cero."""
    def __init__(self, cin, var="t", preentrenado=True, drop=0.1, n_static=0, n_gfs17=0, c_gfs17=20, n_aux=0,
                 dann=False, lc=0, escala=2, p_sd=0.1, **_):
        super().__init__()
        self.escala = escala
        prof, dims = {"t": ((3, 3, 9, 3), (96, 192, 384, 768))}[var]
        self.lc = CabezaLocal(lc, c_gfs17) if lc else None
        self.static = nn.Parameter(torch.zeros(1, n_static, 70, 35)) if n_static else None
        cin = cin + n_static
        self.enc17 = None
        if n_gfs17:
            self.enc17 = nn.Sequential(nn.Conv2d(c_gfs17, 32, 3, padding=1), nn.GELU(),
                                       nn.Conv2d(32, 32, 3, padding=1), nn.GELU(), nn.Conv2d(32, n_gfs17, 1))
            self.register_buffer("M17", torch.from_numpy(matriz_interp()))
            cin = cin + n_gfs17
        tot, k = sum(prof), 0
        capas = [nn.Sequential(nn.Conv2d(cin, dims[0], 4, 4), _LN2d(dims[0], eps=1e-6))]
        for e in range(4):
            if e:
                capas.append(nn.Sequential(_LN2d(dims[e - 1], eps=1e-6), nn.Conv2d(dims[e - 1], dims[e], 2, 2)))
            bl = []
            for _ in range(prof[e]):
                bl.append(_BloqueCNX(dims[e], p_sd * k / (tot - 1))); k += 1
            capas.append(nn.Sequential(*bl))
        self.features = nn.Sequential(*capas)
        dec = lambda ci, co: nn.Sequential(nn.Conv2d(ci, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU(),
                                           nn.Conv2d(co, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU())
        self.nativa = dec(cin, 64)                                                  # 72 × 40 (3 km), entrenable
        self.drop = nn.Dropout2d(drop)
        self.dom = nn.Sequential(nn.LayerNorm(dims[3]), nn.Linear(dims[3], 64), nn.GELU(), nn.Linear(64, 1)) if dann else None
        self.d4, self.d3 = dec(dims[3] + dims[2], 256), dec(256 + dims[1], 128)
        self.d2, self.d1 = dec(128 + dims[0], 64), dec(64 + 64, 64)
        self.sal = nn.Conv2d(64, 4 + n_aux, 1)
        nn.init.zeros_(self.sal.weight); nn.init.zeros_(self.sal.bias)
        self.enc_nombres = ("features.",)
        if preentrenado:
            sd = torch.hub.load_state_dict_from_url(CONVNEXT_URL[var], map_location="cpu", progress=False)
            sd = {k_: v for k_, v in sd.items() if k_.startswith("features.")}
            w = sd["features.0.0.weight"]                                            # (96, 3, 4, 4)
            sd["features.0.0.weight"] = w.repeat(1, int(np.ceil(cin / 3)), 1, 1)[:, :cin] * (3 / cin)
            falta, sobra = self.load_state_dict(sd, strict=False)
            assert not sobra and all(not k_.startswith(self.enc_nombres) for k_ in falta), (sobra, falta)

    def grupos_lr(self, lr, f_enc):
        enc = [p for n, p in self.named_parameters() if n.startswith(self.enc_nombres)]
        resto = [p for n, p in self.named_parameters() if not n.startswith(self.enc_nombres)]
        return [{"params": enc, "lr": lr * f_enc}, {"params": resto, "lr": lr}]

    def codificar(self, x, g=None):
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x0 = F.pad(x, (0, 5, 0, 2), mode="replicate")                               # 72 × 40
        xe = x0 if self.escala == 1 else F.interpolate(x0, scale_factor=self.escala, mode="bilinear", align_corners=False)
        f = self.features
        s1 = f[1](f[0](xe))                                                          # 36 × 20 con escala 2
        s2 = f[3](f[2](s1))                                                          # 18 × 10
        s3 = f[5](f[4](s2))                                                          # 9 × 5
        c = f[7](f[6](s3))                                                           # 4 × 2
        return x0, s1, s2, s3, self.drop(c)

    def forward(self, x, g=None, con_cuello=False):
        x0, s1, s2, s3, c = self.codificar(x, g)
        up = lambda t, ref: F.interpolate(t, size=ref.shape[-2:], mode="bilinear", align_corners=False)
        d = self.d4(torch.cat([up(c, s3), s3], 1))
        d = self.d3(torch.cat([up(d, s2), s2], 1))
        d = self.d2(torch.cat([up(d, s1), s1], 1))
        d = self.d1(torch.cat([up(d, x0), self.nativa(x0)], 1))
        o = self.sal(d)[..., :70, :35]
        if self.lc is not None:
            o = torch.cat([o[:, :4] + self.lc(g), o[:, 4:]], 1)
        return (o, c) if con_cuello else o

    def cuello(self, x, g=None):
        return self.codificar(x, g)[-1]


SWIN_URL = {"t": "https://download.pytorch.org/models/swin_t-704ceda3.pth"}     # it. 236 (torchvision, ImageNet-1k)


class _AtencionVentana(nn.Module):
    """ShiftedWindowAttention de torchvision (V1; mismos nombres de pesos y la misma máscara de las ventanas desplazadas)."""
    def __init__(self, c, cabezas, v=7, desp=0):
        super().__init__()
        self.c, self.h, self.v, self.desp = c, cabezas, v, desp
        self.qkv, self.proj = nn.Linear(c, 3 * c), nn.Linear(c, c)
        self.relative_position_bias_table = nn.Parameter(torch.zeros((2 * v - 1) ** 2, cabezas))
        co = torch.flatten(torch.stack(torch.meshgrid(torch.arange(v), torch.arange(v), indexing="ij")), 1)
        rel = (co[:, :, None] - co[:, None, :]).permute(1, 2, 0).contiguous()
        rel[:, :, 0] += v - 1; rel[:, :, 1] += v - 1; rel[:, :, 0] *= 2 * v - 1
        self.register_buffer("relative_position_index", rel.sum(-1).flatten())

    def forward(self, x):                                       # x: (B, H, W, C)
        B, H, W, C = x.shape
        v, h = self.v, self.h
        x = F.pad(x, (0, 0, 0, (v - W % v) % v, 0, (v - H % v) % v))
        _, pH, pW, _ = x.shape
        d = [self.desp if v < pH else 0, self.desp if v < pW else 0]
        if sum(d):
            x = torch.roll(x, shifts=(-d[0], -d[1]), dims=(1, 2))
        nv = (pH // v) * (pW // v)
        x = x.view(B, pH // v, v, pW // v, v, C).permute(0, 1, 3, 2, 4, 5).reshape(B * nv, v * v, C)
        qkv = self.qkv(x).reshape(x.size(0), x.size(1), 3, h, C // h).permute(2, 0, 3, 1, 4)
        q, k, val = qkv[0] * (C // h) ** -0.5, qkv[1], qkv[2]
        a = q @ k.transpose(-2, -1)
        sesgo = self.relative_position_bias_table[self.relative_position_index.view(-1)].view(v * v, v * v, -1)
        a = a + sesgo.permute(2, 0, 1).contiguous().unsqueeze(0)
        if sum(d):
            m = x.new_zeros((pH, pW))
            n = 0
            for hs in ((0, -v), (-v, -d[0]), (-d[0], None)):
                for ws in ((0, -v), (-v, -d[1]), (-d[1], None)):
                    m[hs[0]:hs[1], ws[0]:ws[1]] = n; n += 1
            m = m.view(pH // v, v, pW // v, v).permute(0, 2, 1, 3).reshape(nv, v * v)
            m = m.unsqueeze(1) - m.unsqueeze(2)
            m = m.masked_fill(m != 0, -100.0).masked_fill(m == 0, 0.0)
            a = (a.view(x.size(0) // nv, nv, h, x.size(1), x.size(1)) + m.unsqueeze(1).unsqueeze(0)).view(-1, h, x.size(1), x.size(1))
        x = (F.softmax(a, dim=-1) @ val).transpose(1, 2).reshape(x.size(0), x.size(1), C)
        x = self.proj(x)
        x = x.view(B, pH // v, pW // v, v, v, C).permute(0, 1, 3, 2, 4, 5).reshape(B, pH, pW, C)
        if sum(d):
            x = torch.roll(x, shifts=(d[0], d[1]), dims=(1, 2))
        return x[:, :H, :W, :].contiguous()


class _BloqueSwin(nn.Module):
    """SwinTransformerBlock de torchvision (mismos nombres de pesos): canales al final, profundidad estocástica por muestra."""
    def __init__(self, c, cabezas, desp, p_sd):
        super().__init__()
        self.norm1, self.norm2 = nn.LayerNorm(c, eps=1e-5), nn.LayerNorm(c, eps=1e-5)
        self.attn = _AtencionVentana(c, cabezas, 7, desp)
        self.mlp = nn.Sequential(nn.Linear(c, 4 * c), nn.GELU(), nn.Dropout(0.0), nn.Linear(4 * c, c), nn.Dropout(0.0))
        self.p_sd = p_sd

    def _sd(self, y):
        if self.training and self.p_sd > 0:
            m = torch.empty(y.shape[0], 1, 1, 1, device=y.device, dtype=y.dtype).bernoulli_(1 - self.p_sd)
            return y * m / (1 - self.p_sd)
        return y

    def forward(self, x):
        x = x + self._sd(self.attn(self.norm1(x)))
        return x + self._sd(self.mlp(self.norm2(x)))


class _Fusion(nn.Module):
    """PatchMerging de torchvision: 2×2 vecinos → 4C canales → LayerNorm → lineal a 2C."""
    def __init__(self, c):
        super().__init__()
        self.reduction, self.norm = nn.Linear(4 * c, 2 * c, bias=False), nn.LayerNorm(4 * c)

    def forward(self, x):
        H, W = x.shape[1:3]
        x = F.pad(x, (0, 0, 0, W % 2, 0, H % 2))
        x = torch.cat([x[:, 0::2, 0::2], x[:, 1::2, 0::2], x[:, 0::2, 1::2], x[:, 1::2, 1::2]], -1)
        return self.reduction(self.norm(x))


class UNetSwin(UNetConvNeXt):
    """It. 236: U-Net con codificador Swin-T preentrenado en ImageNet (pesos públicos de torchvision `swin_t-704ceda3`).
    Atención dentro de ventanas de 7×7 (desplazadas en bloques alternos): otro sesgo que las convoluciones de las ResNet y
    del ConvNeXt. Mismo armazón que `UNetConvNeXt` (entrada × escala, etapa nativa a 3 km, decodificador U-Net)."""
    def __init__(self, cin, var="t", preentrenado=True, p_sd=0.2, **kw):
        super().__init__(cin, var="t", preentrenado=False, p_sd=0.0, **kw)          # arma el decodificador y las entradas
        cin = self.nativa[0].in_channels
        prof, cab, dims = (2, 2, 6, 2), (3, 6, 12, 24), (96, 192, 384, 768)
        tot, k = sum(prof), 0
        capas = [nn.Sequential(nn.Conv2d(cin, dims[0], 4, 4), _Permutar((0, 2, 3, 1)), nn.LayerNorm(dims[0]))]
        for e in range(4):
            if e:
                capas.append(_Fusion(dims[e - 1]))
            bl = []
            for i in range(prof[e]):
                bl.append(_BloqueSwin(dims[e], cab[e], 0 if i % 2 == 0 else 3, p_sd * k / (tot - 1))); k += 1
            capas.append(nn.Sequential(*bl))
        self.features = nn.Sequential(*capas)
        if preentrenado:
            sd = torch.hub.load_state_dict_from_url(SWIN_URL[var], map_location="cpu", progress=False)
            sd = {k_: v for k_, v in sd.items() if k_.startswith("features.")}
            w = sd["features.0.0.weight"]
            sd["features.0.0.weight"] = w.repeat(1, int(np.ceil(cin / 3)), 1, 1)[:, :cin] * (3 / cin)
            falta, sobra = self.load_state_dict(sd, strict=False)
            assert not sobra and all(not k_.startswith(self.enc_nombres) for k_ in falta), (sobra, falta)

    def codificar(self, x, g=None):
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x0 = F.pad(x, (0, 5, 0, 2), mode="replicate")                               # 72 × 40
        xe = x0 if self.escala == 1 else F.interpolate(x0, scale_factor=self.escala, mode="bilinear", align_corners=False)
        f, cf = self.features, (lambda t: t.permute(0, 3, 1, 2))
        s1 = f[1](f[0](xe))                                                          # (B, 36, 20, 96) con escala 2
        s2 = f[3](f[2](s1))
        s3 = f[5](f[4](s2))
        c = f[7](f[6](s3))
        return x0, cf(s1), cf(s2), cf(s3), self.drop(cf(c))


EFFNET_URL = {"b0": "https://download.pytorch.org/models/efficientnet_b0_rwightman-7f5810bc.pth"}   # it. 237 (torchvision)


def _cna(ci, co, k, s=1, grupos=1, act=True):
    """Conv2dNormActivation de torchvision (0 = conv, 1 = norma, 2 = SiLU) con GroupNorm(8) en lugar de BatchNorm."""
    m = [nn.Conv2d(ci, co, k, s, (k - 1) // 2, groups=grupos, bias=False), nn.GroupNorm(8, co)]
    return nn.Sequential(*(m + [nn.SiLU()] if act else m))


class _SE(nn.Module):
    def __init__(self, c, cr):
        super().__init__()
        self.fc1, self.fc2 = nn.Conv2d(c, cr, 1), nn.Conv2d(cr, c, 1)

    def forward(self, x):
        return x * torch.sigmoid(self.fc2(F.silu(self.fc1(x.mean((2, 3), keepdim=True)))))


class _MBConv(nn.Module):
    """MBConv de torchvision (mismos nombres: block.0 expansión, block.1 en profundidad, block.2 SE, block.3 proyección)."""
    def __init__(self, ci, co, exp, k, s, p_sd):
        super().__init__()
        ce = ci * exp
        capas = ([_cna(ci, ce, 1)] if exp != 1 else []) + [_cna(ce, ce, k, s, ce), _SE(ce, max(1, ci // 4)), _cna(ce, co, 1, act=False)]
        self.block = nn.Sequential(*capas)
        self.res, self.p_sd = (s == 1 and ci == co), p_sd

    def forward(self, x):
        y = self.block(x)
        if not self.res:
            return y
        if self.training and self.p_sd > 0:
            m = torch.empty(y.shape[0], 1, 1, 1, device=y.device, dtype=y.dtype).bernoulli_(1 - self.p_sd)
            y = y * m / (1 - self.p_sd)
        return x + y


class UNetEffNet(UNetConvNeXt):
    """It. 237: U-Net con codificador EfficientNet-B0 preentrenado en ImageNet (torchvision `efficientnet_b0_rwightman`):
    convoluciones en profundidad con SE y SiLU, otra familia que las ResNet. BatchNorm → GroupNorm(8) con el γ, β
    preentrenados (como 217). Paso total 32 como la ResNet: con la entrada duplicada la 1.ª etapa queda a 3 km."""
    CONF = ((1, 3, 1, 32, 16, 1), (6, 3, 2, 16, 24, 2), (6, 5, 2, 24, 40, 2), (6, 3, 2, 40, 80, 3),
            (6, 5, 1, 80, 112, 3), (6, 5, 2, 112, 192, 4), (6, 3, 1, 192, 320, 1))

    def __init__(self, cin, var="b0", preentrenado=True, p_sd=0.2, **kw):
        super().__init__(cin, var="t", preentrenado=False, p_sd=0.0, **kw)
        cin = self.nativa[0].in_channels
        tot, k = sum(c[5] for c in self.CONF), 0
        capas = [_cna(cin, 32, 3, 2)]
        for exp, ks, s, ci, co, n in self.CONF:
            bl = []
            for i in range(n):
                bl.append(_MBConv(ci if i == 0 else co, co, exp, ks, s if i == 0 else 1, p_sd * k / tot)); k += 1
            capas.append(nn.Sequential(*bl))
        capas.append(_cna(320, 1280, 1))
        self.features = nn.Sequential(*capas)
        dec = lambda ci, co: nn.Sequential(nn.Conv2d(ci, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU(),
                                           nn.Conv2d(co, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU())
        self.d4, self.d3 = dec(1280 + 112, 256), dec(256 + 40, 128)
        self.d2, self.d1 = dec(128 + 24, 64), dec(64 + 16, 64)
        self.d0 = dec(64 + 64, 64)
        self.dom = nn.Sequential(nn.LayerNorm(1280), nn.Linear(1280, 64), nn.GELU(), nn.Linear(64, 1)) if self.dom is not None else None
        if preentrenado:
            sd = torch.hub.load_state_dict_from_url(EFFNET_URL[var], map_location="cpu", progress=False)
            sd = {k_.replace("running_", "IGNORAR_"): v for k_, v in sd.items() if k_.startswith("features.")}
            sd = {k_: v for k_, v in sd.items() if "IGNORAR_" not in k_ and "num_batches" not in k_}
            w = sd["features.0.0.weight"]                                            # (32, 3, 3, 3)
            sd["features.0.0.weight"] = w.repeat(1, int(np.ceil(cin / 3)), 1, 1)[:, :cin] * (3 / cin)
            falta, sobra = self.load_state_dict(sd, strict=False)
            assert not sobra and all(not k_.startswith(self.enc_nombres) for k_ in falta), (sobra, falta)

    def codificar(self, x, g=None):
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x0 = F.pad(x, (0, 5, 0, 2), mode="replicate")                               # 72 × 40
        xe = x0 if self.escala == 1 else F.interpolate(x0, scale_factor=self.escala, mode="bilinear", align_corners=False)
        f = self.features
        s1 = f[1](f[0](xe))                                                          # 16 c, 72 × 40 con escala 2
        s2 = f[2](s1)                                                                # 24 c, 36 × 20
        s3 = f[3](s2)                                                                # 40 c, 18 × 10
        s4 = f[5](f[4](s3))                                                          # 112 c, 9 × 5
        c = f[8](f[7](f[6](s4)))                                                     # 1280 c, 5 × 3
        return x0, s1, s2, s3, s4, self.drop(c)

    def forward(self, x, g=None, con_cuello=False):
        x0, s1, s2, s3, s4, c = self.codificar(x, g)
        up = lambda t, ref: F.interpolate(t, size=ref.shape[-2:], mode="bilinear", align_corners=False)
        d = self.d4(torch.cat([up(c, s4), s4], 1))
        d = self.d3(torch.cat([up(d, s3), s3], 1))
        d = self.d2(torch.cat([up(d, s2), s2], 1))
        d = self.d1(torch.cat([up(d, s1), s1], 1))
        d = self.d0(torch.cat([up(d, x0), self.nativa(x0)], 1))
        o = self.sal(d)[..., :70, :35]
        if self.lc is not None:
            o = torch.cat([o[:, :4] + self.lc(g), o[:, 4:]], 1)
        return (o, c) if con_cuello else o


DINO_URL = {"s14": "https://dl.fbaipublicfiles.com/dinov2/dinov2_vits14/dinov2_vits14_pretrain.pth"}   # it. 238 (Meta, público)


class _BloqueViT(nn.Module):
    """Bloque de DINOv2 (mismos nombres de pesos): pre-norma, atención global, LayerScale y MLP con GELU."""
    def __init__(self, c, cabezas, p_sd):
        super().__init__()
        self.h, self.p_sd = cabezas, p_sd
        self.norm1, self.norm2 = nn.LayerNorm(c, eps=1e-6), nn.LayerNorm(c, eps=1e-6)
        self.attn = nn.Module(); self.attn.qkv = nn.Linear(c, 3 * c); self.attn.proj = nn.Linear(c, c)
        self.mlp = nn.Module(); self.mlp.fc1 = nn.Linear(c, 4 * c); self.mlp.fc2 = nn.Linear(4 * c, c)
        self.ls1, self.ls2 = nn.Module(), nn.Module()
        self.ls1.gamma = nn.Parameter(torch.full((c,), 1e-5)); self.ls2.gamma = nn.Parameter(torch.full((c,), 1e-5))

    def _sd(self, y):
        if self.training and self.p_sd > 0:
            m = torch.empty(y.shape[0], 1, 1, device=y.device, dtype=y.dtype).bernoulli_(1 - self.p_sd)
            return y * m / (1 - self.p_sd)
        return y

    def forward(self, x):                                          # (B, N, C)
        B, N, C = x.shape
        q, k, v = self.attn.qkv(self.norm1(x)).reshape(B, N, 3, self.h, C // self.h).permute(2, 0, 3, 1, 4)
        a = F.scaled_dot_product_attention(q, k, v).transpose(1, 2).reshape(B, N, C)
        x = x + self._sd(self.ls1.gamma * self.attn.proj(a))
        return x + self._sd(self.ls2.gamma * self.mlp.fc2(F.gelu(self.mlp.fc1(self.norm2(x)))))


class UNetViT(nn.Module):
    """It. 238: codificador ViT-S/14 de DINOv2 (Oquab et al. 2023; pesos públicos de Meta, preentrenado auto-supervisado en
    LVD-142M) con un decodificador convolucional. Atención GLOBAL entre todas las fichas (otro sesgo que las CNN y que la
    ventana del Swin). La entrada (72×40) se lleva a fichas × 14 px; por defecto 18×10 fichas (cada una = 4×4 celdas de
    3 km). La posición se interpola (bicúbica) de la grilla 37×37 preentrenada. Rasgos de los bloques 3, 6, 9 y 12 (como
    DPT) → 18×10; una rama convolucional entrenable da los saltos a 36×20 y 72×40. Salida iniciada en cero."""
    def __init__(self, cin, var="s14", preentrenado=True, drop=0.1, n_static=0, n_gfs17=0, c_gfs17=20, n_aux=0,
                 dann=False, lc=0, fichas=(18, 10), p_sd=0.1, **_):
        super().__init__()
        c, prof, cab = 384, 12, 6
        self.fichas = fichas
        self.lc = CabezaLocal(lc, c_gfs17) if lc else None
        self.static = nn.Parameter(torch.zeros(1, n_static, 70, 35)) if n_static else None
        cin = cin + n_static
        self.enc17 = None
        if n_gfs17:
            self.enc17 = nn.Sequential(nn.Conv2d(c_gfs17, 32, 3, padding=1), nn.GELU(),
                                       nn.Conv2d(32, 32, 3, padding=1), nn.GELU(), nn.Conv2d(32, n_gfs17, 1))
            self.register_buffer("M17", torch.from_numpy(matriz_interp()))
            cin = cin + n_gfs17
        self.patch_embed = nn.Module(); self.patch_embed.proj = nn.Conv2d(cin, c, 14, 14)
        self.cls_token = nn.Parameter(torch.zeros(1, 1, c))
        self.pos = nn.Parameter(torch.zeros(1, 1 + fichas[0] * fichas[1], c))
        self.blocks = nn.ModuleList([_BloqueViT(c, cab, p_sd * i / (prof - 1)) for i in range(prof)])
        self.norm = nn.LayerNorm(c, eps=1e-6)
        self.toma = (2, 5, 8, 11)
        self.normas = nn.ModuleList([nn.LayerNorm(c, eps=1e-6) for _ in self.toma[:-1]])
        dec = lambda ci, co: nn.Sequential(nn.Conv2d(ci, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU(),
                                           nn.Conv2d(co, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU())
        self.nativa = dec(cin, 64)                                                   # 72 × 40
        self.media = nn.Sequential(nn.Conv2d(64, 96, 3, 2, 1), nn.GroupNorm(8, 96), nn.GELU(), dec(96, 96))   # 36 × 20
        self.fusion = nn.Sequential(nn.Conv2d(4 * c, 256, 1), nn.GroupNorm(8, 256), nn.GELU())
        self.drop = nn.Dropout2d(drop)
        self.d2, self.d1 = dec(256 + 96, 128), dec(128 + 64, 64)
        self.sal = nn.Conv2d(64, 4 + n_aux, 1)
        nn.init.zeros_(self.sal.weight); nn.init.zeros_(self.sal.bias)
        self.dom = nn.Sequential(nn.LayerNorm(c), nn.Linear(c, 64), nn.GELU(), nn.Linear(64, 1)) if dann else None
        self.enc_nombres = ("patch_embed.", "cls_token", "pos", "blocks.", "norm.")
        if preentrenado:
            sd = torch.hub.load_state_dict_from_url(DINO_URL[var], map_location="cpu", progress=False)
            pe = sd.pop("pos_embed"); sd.pop("mask_token", None)
            n0 = int(round((pe.shape[1] - 1) ** 0.5))
            g = pe[:, 1:].reshape(1, n0, n0, c).permute(0, 3, 1, 2)
            g = F.interpolate(g, size=fichas, mode="bicubic", align_corners=False).permute(0, 2, 3, 1).reshape(1, -1, c)
            sd["pos"] = torch.cat([pe[:, :1], g], 1)
            w = sd["patch_embed.proj.weight"]
            sd["patch_embed.proj.weight"] = w.repeat(1, int(np.ceil(cin / 3)), 1, 1)[:, :cin] * (3 / cin)
            falta, sobra = self.load_state_dict(sd, strict=False)
            assert not sobra and all(not k_.startswith(self.enc_nombres) for k_ in falta), (sobra, falta)

    def grupos_lr(self, lr, f_enc):
        enc = [p for n, p in self.named_parameters() if n.startswith(self.enc_nombres)]
        resto = [p for n, p in self.named_parameters() if not n.startswith(self.enc_nombres)]
        return [{"params": enc, "lr": lr * f_enc}, {"params": resto, "lr": lr}]

    def codificar(self, x, g=None):
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x0 = F.pad(x, (0, 5, 0, 2), mode="replicate")                               # 72 × 40
        fh, fw = self.fichas
        xe = F.interpolate(x0, size=(14 * fh, 14 * fw), mode="bilinear", align_corners=False)
        t = self.patch_embed.proj(xe).flatten(2).transpose(1, 2)                     # (B, fh·fw, C)
        t = torch.cat([self.cls_token.expand(t.shape[0], -1, -1), t], 1) + self.pos
        sal = []
        for i, b in enumerate(self.blocks):
            t = b(t)
            if i in self.toma:
                sal.append(t)
        sal = [n(s) for n, s in zip(self.normas, sal[:-1])] + [self.norm(sal[-1])]
        mapas = [s[:, 1:].transpose(1, 2).reshape(s.shape[0], -1, fh, fw) for s in sal]
        return x0, torch.cat(mapas, 1), sal[-1][:, 1:]

    def forward(self, x, g=None, con_cuello=False):
        x0, m, tok = self.codificar(x, g)
        up = lambda t, ref: F.interpolate(t, size=ref.shape[-2:], mode="bilinear", align_corners=False)
        n1 = self.nativa(x0); n2 = self.media(n1)
        d = self.drop(self.fusion(m))
        d = self.d2(torch.cat([up(d, n2), n2], 1))
        d = self.d1(torch.cat([up(d, n1), n1], 1))
        o = self.sal(d)[..., :70, :35]
        if self.lc is not None:
            o = torch.cat([o[:, :4] + self.lc(g), o[:, 4:]], 1)
        return (o, tok.transpose(1, 2)[..., None]) if con_cuello else o

    def cuello(self, x, g=None):
        return self.codificar(x, g)[-1].transpose(1, 2)[..., None]


VGG_URL = {"16": "https://download.pytorch.org/models/vgg16_bn-6c64b313.pth",       # it. 241 (torchvision, ImageNet-1k)
           "11": "https://download.pytorch.org/models/vgg11_bn-6002323d.pth"}
VGG_CFG = {"16": (64, 64, "M", 128, 128, "M", 256, 256, 256, "M", 512, 512, 512, "M", 512, 512, 512),
           "11": (64, "M", 128, "M", 256, 256, "M", 512, 512, "M", 512, 512)}


class UNetVGG(UNetConvNeXt):
    """It. 241: U-Net con codificador VGG-BN preentrenado (torchvision): convoluciones 3×3 planas, sin atajos residuales (el
    codificador de la U-Net original). BatchNorm → GroupNorm(32) con el γ, β preentrenados. Sin agrandar la entrada
    (escala 1): la 1.ª etapa queda a 3 km y las siguientes a 6, 12, 24 y 48 km (se omite el último max-pool)."""
    def __init__(self, cin, var="16", preentrenado=True, p_sd=0.0, **kw):
        kw["escala"] = 1
        super().__init__(cin, var="t", preentrenado=False, p_sd=0.0, **kw)
        cin = self.nativa[0].in_channels
        capas, ci, self.cortes = [], cin, []
        for v in VGG_CFG[var]:
            if v == "M":
                self.cortes.append(len(capas)); capas.append(nn.MaxPool2d(2, 2))
            else:
                capas += [nn.Conv2d(ci, v, 3, padding=1), nn.GroupNorm(32, v), nn.ReLU(inplace=True)]; ci = v
        self.features = nn.Sequential(*capas)
        dec = lambda ci_, co: nn.Sequential(nn.Conv2d(ci_, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU(),
                                            nn.Conv2d(co, co, 3, padding=1), nn.GroupNorm(8, co), nn.GELU())
        self.d4, self.d3 = dec(512 + 512, 256), dec(256 + 256, 128)
        self.d2, self.d1 = dec(128 + 128, 64), dec(64 + 64, 64)
        self.dom = nn.Sequential(nn.LayerNorm(512), nn.Linear(512, 64), nn.GELU(), nn.Linear(64, 1)) if self.dom is not None else None
        if preentrenado:
            sd = torch.hub.load_state_dict_from_url(VGG_URL[var], map_location="cpu", progress=False)
            sd = {k_: v for k_, v in sd.items() if k_.startswith("features.") and "running_" not in k_ and "num_batches" not in k_}
            w = sd["features.0.weight"]                                              # (64, 3, 3, 3)
            sd["features.0.weight"] = w.repeat(1, int(np.ceil(cin / 3)), 1, 1)[:, :cin] * (3 / cin)
            falta, sobra = self.load_state_dict(sd, strict=False)
            assert not sobra and all(not k_.startswith(self.enc_nombres) for k_ in falta), (sobra, falta)

    def codificar(self, x, g=None):
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x0 = F.pad(x, (0, 5, 0, 2), mode="replicate")                               # 72 × 40
        sal, h, a = [], x0, 0
        for c_ in self.cortes + [len(self.features)]:
            h = self.features[a:c_](h); sal.append(h); a = c_
        return x0, sal[0], sal[1], sal[2], sal[3], self.drop(sal[4])                # 72×40, 36×20, 18×10, 9×5, 4×2

    def forward(self, x, g=None, con_cuello=False):
        x0, s1, s2, s3, s4, c = self.codificar(x, g)
        up = lambda t, ref: F.interpolate(t, size=ref.shape[-2:], mode="bilinear", align_corners=False)
        d = self.d4(torch.cat([up(c, s4), s4], 1))
        d = self.d3(torch.cat([up(d, s3), s3], 1))
        d = self.d2(torch.cat([up(d, s2), s2], 1))
        d = self.d1(torch.cat([up(d, s1), s1], 1))
        o = self.sal(d)[..., :70, :35]
        if self.lc is not None:
            o = torch.cat([o[:, :4] + self.lc(g), o[:, 4:]], 1)
        return (o, c) if con_cuello else o


class ParNCL(nn.Module):
    """I5 · par de U-Net entrenadas juntas con aprendizaje de correlación negativa (Liu y Yao 1999). La predicción es
    el promedio del par; `ambos` devuelve las dos salidas para la pérdida."""
    def __init__(self, *args, **kw):
        super().__init__()
        self.n1, self.n2 = UNet(*args, **kw), UNet(*args, **kw)

    def ambos(self, x, g=None):
        return self.n1(x, g), self.n2(x, g)

    def forward(self, x, g=None):
        o1, o2 = self.ambos(x, g)
        return (o1 + o2) / 2


class RedPlana(nn.Module):
    """Red "plana" de alta resolución (estilo EDSR/VDSR): bloques residuales siempre a 70×35, sin achicar el mapa.
    Ve más el detalle local y menos el panorama que la U-Net: se espera que se equivoque distinto (diversidad).
    Mismas entradas extra que la U-Net (mapa estático aprendido y codificador del GFS 17×13). Salida en cero al inicio."""
    def __init__(self, cin, n_bloques=16, c=64, drop=0.1, n_static=0, n_gfs17=0, c_gfs17=20, **_):
        super().__init__()
        self.static = nn.Parameter(torch.zeros(1, n_static, 70, 35)) if n_static else None
        cin = cin + n_static
        self.enc17 = None
        if n_gfs17:
            self.enc17 = nn.Sequential(nn.Conv2d(c_gfs17, 32, 3, padding=1), nn.GELU(),
                                       nn.Conv2d(32, 32, 3, padding=1), nn.GELU(), nn.Conv2d(32, n_gfs17, 1))
            self.register_buffer("M17", torch.from_numpy(matriz_interp()))
            cin = cin + n_gfs17
        self.ent = nn.Conv2d(cin, c, 3, padding=1)
        self.cuerpo = nn.Sequential(*[Bloque(c, drop if i % 2 else 0.0) for i in range(n_bloques)])
        self.sal = nn.Conv2d(c, 4, 1)
        nn.init.zeros_(self.sal.weight); nn.init.zeros_(self.sal.bias)

    def forward(self, x, g=None):
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        return self.sal(self.cuerpo(self.ent(x)))


class EspectralConv2d(nn.Module):
    """Capa espectral de la FNO (Li et al. 2021): mezcla global de los modos de Fourier más bajos (m1 × m2), con pesos
    complejos guardados como reales (para AdamW y EMA)."""
    def __init__(self, cin, cout, m1, m2):
        super().__init__()
        self.m1, self.m2, self.cout = m1, m2, cout
        esc = 1 / (cin * cout)
        self.w1 = nn.Parameter(esc * torch.rand(cin, cout, m1, m2, 2))
        self.w2 = nn.Parameter(esc * torch.rand(cin, cout, m1, m2, 2))

    def forward(self, x):
        B, C, H, W = x.shape
        xf = torch.fft.rfft2(x.float())
        out = torch.zeros(B, self.cout, H, W // 2 + 1, dtype=torch.cfloat, device=x.device)
        m1, m2 = min(self.m1, H // 2), min(self.m2, W // 2 + 1)
        w1, w2 = torch.view_as_complex(self.w1), torch.view_as_complex(self.w2)
        out[:, :, :m1, :m2] = torch.einsum("bixy,ioxy->boxy", xf[:, :, :m1, :m2], w1[:, :, :m1, :m2])
        out[:, :, -m1:, :m2] = torch.einsum("bixy,ioxy->boxy", xf[:, :, -m1:, :m2], w2[:, :, :m1, :m2])
        return torch.fft.irfft2(out, s=(H, W))


class FNO2d(nn.Module):
    """Pista 2 (paso atrás): Fourier Neural Operator con núcleo local (Li et al. 2021; Liu-Schiaffini et al. 2024).
    Cada capa: x + drop(GELU(espectral(x) + 1×1(x) + 3×3 en profundidad(x))). Ve todo el dominio por frecuencias en vez
    de vecindarios y escalas como la U-Net. Mismas entradas extra (mapa estático, codificador GFS 17×13); salida en cero."""
    def __init__(self, cin, ancho=32, m1=12, m2=10, capas=4, drop=0.1, n_static=0, n_gfs17=0, c_gfs17=20, pad=8,
                 dann=False, lc=0, **_):
        super().__init__()
        self.lc = CabezaLocal(lc, c_gfs17) if lc else None
        # DANN: mismo clasificador de dominio que la U-Net, sobre las features de la última capa espectral promediadas
        self.dom = nn.Sequential(nn.LayerNorm(ancho), nn.Linear(ancho, 64), nn.GELU(), nn.Linear(64, 1)) if dann else None
        self.static = nn.Parameter(torch.zeros(1, n_static, 70, 35)) if n_static else None
        cin = cin + n_static
        self.enc17 = None
        if n_gfs17:
            self.enc17 = nn.Sequential(nn.Conv2d(c_gfs17, 32, 3, padding=1), nn.GELU(),
                                       nn.Conv2d(32, 32, 3, padding=1), nn.GELU(), nn.Conv2d(32, n_gfs17, 1))
            self.register_buffer("M17", torch.from_numpy(matriz_interp()))
            cin = cin + n_gfs17
        self.pad = pad
        self.lift = nn.Conv2d(cin, ancho, 1)
        self.esp = nn.ModuleList([EspectralConv2d(ancho, ancho, m1, m2) for _ in range(capas)])
        self.pw = nn.ModuleList([nn.Conv2d(ancho, ancho, 1) for _ in range(capas)])
        self.loc = nn.ModuleList([nn.Conv2d(ancho, ancho, 3, padding=1, groups=ancho) for _ in range(capas)])
        self.drop = nn.Dropout2d(drop)
        self.proj = nn.Sequential(nn.Conv2d(ancho, 128, 1), nn.GELU(), nn.Conv2d(128, 4, 1))
        nn.init.zeros_(self.proj[-1].weight); nn.init.zeros_(self.proj[-1].bias)

    def cuello(self, x, g=None):
        """Features de la última capa espectral, recortadas al dominio (DANN)."""
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x = F.pad(self.lift(x), (0, self.pad, 0, self.pad))          # relleno contra la periodicidad de la FFT
        for e, p, l in zip(self.esp, self.pw, self.loc):
            x = x + self.drop(F.gelu(e(x) + p(x) + l(x)))
        return x[..., :70, :35]

    def forward(self, x, g=None, con_cuello=False):
        c = self.cuello(x, g)
        o = self.proj(c)
        if self.lc is not None:
            o = o + self.lc(g)
        return (o, c) if con_cuello else o


class ConvGRU(nn.Module):
    """Celda GRU convolucional (Ballas et al. 2015; ConvLSTM de Shi et al. 2015 con compuertas GRU)."""
    def __init__(self, c, k=3):
        super().__init__()
        self.zr = nn.Conv2d(2 * c, 2 * c, k, padding=k // 2)
        self.h = nn.Conv2d(2 * c, c, k, padding=k // 2)

    def forward(self, x, h):
        z, r = torch.sigmoid(self.zr(torch.cat([x, h], 1))).chunk(2, 1)
        return (1 - z) * h + z * torch.tanh(self.h(torch.cat([x, r * h], 1)))


class UNetGRU(UNet):
    """I1 · U-Net que recorre el día desde el reinicio del WRF (00 UTC): codificador por hora (pesos compartidos),
    ConvGRU en el cuello de botella (18×10) con estado inicial 0 a las 00 UTC, y decodificador por hora.
    La salida de la GRU entra sumada con una proyección que empieza en cero: al inicio la red es la U-Net normal."""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        c3 = self.s2.in_channels
        self.gru = ConvGRU(c3)
        self.mezcla = nn.Conv2d(c3, c3, 1)
        nn.init.zeros_(self.mezcla.weight); nn.init.zeros_(self.mezcla.bias)

    def forward(self, x, g=None):                           # x: (B, T, c, 70, 35); g: (B, T, cg, 17, 13)
        B, T = x.shape[:2]
        a, b, c = self.codificar(x.flatten(0, 1), None if g is None else g.flatten(0, 1))
        c = self.e3(c)
        cs = c.view(B, T, *c.shape[1:])
        h, hs = torch.zeros_like(cs[:, 0]), []
        for t in range(T):
            h = self.gru(cs[:, t], h); hs.append(h)
        c = c + self.mezcla(torch.stack(hs, 1).flatten(0, 1))
        return self.decodificar(a, b, c)                    # (B·T, 4, 70, 35)


def n_aux_de(a):
    """A (plan v6): canales de salida auxiliares = 8 (t−1 y t+1) si --aux-t, + 1 (relieve) si --aux-relieve."""
    return 8 * bool(getattr(a, "aux_t", 0)) + bool(getattr(a, "aux_relieve", 0))


def agregar_aux_t(Dt):
    """A (plan v6): objetivos auxiliares = residuo Y − GFS en t−1 y t+1 de cada hora de entrenamiento (base GFS)."""
    d = D._datos()
    G = D._feature("gfs", "train")[0]
    idx = Dt["ma"]["idx"].to_numpy()
    partes = []
    for lag in (-1, 1):
        il = D.indice_lag(d["ttr"], lag)[0][idx]
        partes.append(d["Ytr"][il] - G[il])
    R = np.concatenate(partes, -1)                                   # (n, 70, 35, 8)
    Dt = dict(Dt); Dt["Raux"] = torch.from_numpy(np.ascontiguousarray(np.moveaxis(R, -1, 1))).float()
    return Dt


def filtrar(Dt, keep):
    """Copia de Dt con solo las muestras de entrenamiento `keep` (máscara booleana sobre Dt['ma'])."""
    k = torch.from_numpy(np.asarray(keep))
    out = dict(Dt)
    for c in ("Xa", "Ra", "Ga", "eval_a", "w_rec", "Ba", "wv", "Raux"):
        if out.get(c) is not None:
            out[c] = Dt[c][k]
    out["ma"] = Dt["ma"][np.asarray(keep)].reset_index(drop=True)
    return out


def especializar(Dt, a):
    """Especialistas por hora (--horas-ent 'a-b': solo horas UTC a..b en el entrenamiento) y por régimen
    (--peso-fuerte p: las horas con viento GFS 'fuerte' pesan p en la pérdida). Solo usan el GFS (entrada)."""
    if getattr(a, "horas_ent", ""):
        lo, hi = (int(x) for x in a.horas_ent.split("-"))
        h = Dt["ma"]["hora_utc"].to_numpy()
        Dt = filtrar(Dt, (h >= lo) & (h <= hi))
        if getattr(a, "horas_sigma", 0):        # iteración 49: ventana con pesos gaussianos centrados en --horas-centro
            hh = Dt["ma"]["hora_utc"].to_numpy().astype(np.float64)
            w = Dt["w_rec"].numpy().astype(np.float64) * np.exp(-0.5 * ((hh - a.horas_centro) / a.horas_sigma) ** 2)
            Dt = dict(Dt); Dt["w_rec"] = torch.from_numpy((w / w.mean()).astype(np.float32))
    if getattr(a, "peso_fuerte", 0):
        cat = D.catalogo_horas()
        r = cat[cat.conjunto == "train"].set_index("idx").loc[Dt["ma"]["idx"].to_numpy(), "regimen_viento"].to_numpy()
        w = Dt["w_rec"].numpy().astype(np.float64) * np.where(r == "fuerte", a.peso_fuerte, 1.0)
        Dt = dict(Dt); Dt["w_rec"] = torch.from_numpy((w / w.mean()).astype(np.float32))
    return Dt


def bolsa(Dt, k, n=5):
    """A2 (apuesta, I6): copia de Dt sin el bloque k de n bloques de tiempo contiguos del entrenamiento."""
    t = pd.to_datetime(Dt["ma"]["time"].to_numpy(), format="%Y%m%d%H")
    bloque = np.minimum((np.argsort(np.argsort(t)) * n) // len(t), n - 1)
    keep = torch.from_numpy(bloque != k)
    out = dict(Dt)
    for c in ("Xa", "Ra", "Ga", "eval_a", "w_rec", "Ba", "wv", "Raux"):
        if out.get(c) is not None:
            out[c] = Dt[c][keep]
    out["ma"] = Dt["ma"][keep.numpy()].reset_index(drop=True)
    return out


def secuencias(meta):
    """I1: posiciones (n_días, 24) de cada hora UTC del día en el arreglo de `meta` y máscara de horas reales.
    Una hora que falta se rellena con la hora real más cercana del mismo día (máscara 0: no cuenta en la pérdida)."""
    t = pd.to_datetime(meta["time"].to_numpy(), format="%Y%m%d%H")
    dia = np.asarray(t.floor("D")); hh = t.hour.to_numpy()
    S, Mk = [], []
    for dd in np.unique(dia):
        pos = np.where(dia == dd)[0]; hs = hh[pos]
        fila = np.array([pos[np.abs(hs - k).argmin()] for k in range(24)])
        S.append(fila); Mk.append(np.isin(np.arange(24), hs))
    return np.array(S), np.array(Mk)


def perdida(pred, obj, w=None, wv=None):
    """Σ_v RMSE_v(batch) / c_v (alineada con el score oficial). w: peso por muestra (b,) opcional.
    wv: peso por píxel (b, 1, 70, 35) para los canales U y V (E2, rareza del viento), media ≈ 1."""
    d2 = (pred - obj) ** 2
    if wv is not None:
        d2 = torch.cat([d2[:, :2], d2[:, 2:] * wv], 1)
    if MASCARA_PX is None:
        e2 = d2.mean((2, 3))                                # (b, 4)
    else:                                                   # especialista por zona: solo los píxeles de la zona
        mp = MASCARA_PX.to(pred.device)
        e2 = (d2 * mp).sum((2, 3)) / mp.sum()
    if w is not None:
        e2 = e2 * (w / w.mean())[:, None]
    rmse = torch.sqrt(e2.mean(0) + 1e-8)
    return (rmse / CONST.to(pred.device) * MASCARA_VARS.to(pred.device)).sum()


C_VEL = float(np.sqrt((D.CONST[2] ** 2 + D.CONST[3] ** 2) / 2))   # escala del viento (≈ c de U y V)


def perdida_vel_dir(pred_uv, obj_uv, base_uv, lam_vel, lam_dir):
    """S3 · términos auxiliares de viento (Dupuy et al. 2023, NPG): además del RMSE de U y V,
    (a) RMSE de la VELOCIDAD absoluta |base + pred| vs |Y|, que castiga la contracción de la amplitud, y
    (b) error de DIRECCIÓN: ‖û_pred − û_obs‖² ponderado por la velocidad observada (las calmas no cuentan).
    pred_uv, obj_uv: residuos (b,2,H,W); base_uv: predicción base (ridge) de U, V."""
    P = base_uv + pred_uv; Y = base_uv + obj_uv
    sp = torch.sqrt((P ** 2).sum(1) + 1e-6); so = torch.sqrt((Y ** 2).sum(1) + 1e-6)
    l_vel = torch.sqrt(((sp - so) ** 2).mean() + 1e-8) / C_VEL
    du = P / sp[:, None] - Y / so[:, None]
    l_dir = (so * (du ** 2).sum(1)).mean() / so.mean()
    return lam_vel * l_vel + lam_dir * l_dir


# ----------------------------------------------------------------------------- datos
def matriz_interp() -> np.ndarray:
    """Matriz (221, 2450) de la interpolación bilineal GFS 17×13 → WRF 70×35 de datos.gfs_interp
    (se obtiene pasando cada celda del GFS como imagen unitaria)."""
    base = np.eye(17 * 13, dtype=np.float32).reshape(17 * 13, 17, 13, 1)
    return D.gfs_interp(base).reshape(17 * 13, 70 * 35).astype(np.float32)


def indices_vecinos(k):
    """(2450, k²): índice plano (fila·13 + col, fila 0 = sur) de las k×k celdas GFS más cercanas a cada píxel WRF."""
    d = D._datos()
    gl, go, wl, wo = d["gfs_lats"], d["gfs_lons"], d["wrf_lats"], d["wrf_lons"]
    ia = [np.sort(np.argsort(np.abs(gl - x))[:k]) for x in wl]
    ib = [np.sort(np.argsort(np.abs(go - x))[:k]) for x in wo]
    return np.array([[i * len(go) + j for i in ia[a] for j in ib[b]] for a in range(len(wl)) for b in range(len(wo))],
                    dtype=np.int64)


def gfs_crudo(base, idx, lags=D.LAGS):
    """GFS original 17×13 (fila 0 = sur) en t+lag -> (n, 4·len(lags), 17, 13)."""
    d = D._datos()
    X, t = (d["Xtr"], d["ttr"]) if base == "train" else (d["Xte"], d["tte"])
    W = np.concatenate([X[D.indice_lag(t, L)[0]] for L in lags], -1)[idx]
    return np.moveaxis(W, -1, 1).astype(np.float32)


def pesos_viento(Y, alfa, ref=None):
    """E2 · peso por rareza de la velocidad del viento real (DenseLoss, Steininger et al. 2021):
    w(s) = (densidad(s) / densidad media)^(−α), histograma con bins de 0.5 m/s, recorte [0.2, 10] y media 1.
    Se aplica por píxel a la pérdida de U y V. Usa Y del train (el objetivo), nunca del val."""
    s = np.hypot(Y[..., 2], Y[..., 3]).astype(np.float64)
    ref = s if ref is None else ref
    bins = np.arange(0, ref.max() + 1.0, 0.5)
    dens, _ = np.histogram(ref, bins=bins, density=True)
    dens = np.maximum(dens, 1e-4)
    k = np.clip(np.digitize(s, bins) - 1, 0, len(dens) - 1)
    w = np.clip((dens[k] / dens.mean()) ** (-alfa), 0.2, 10.0)
    return (w / w.mean()).astype(np.float32)


def preparar(contexto, R, feats, ridge_in, coords, glob=False, sobre="ridge", lead=False, vida_media=None,
             lags=D.LAGS, ctx=False, peso_regimen=None, todas=False, peso_viento=0.0, lags17=None,
             pseudo="", pseudo_peso=1.0, dann_obj=""):
    """Tensores de entrada/objetivo para un contexto (F1/F2/F3 o 'final').
    sobre='ridge': la red corrige la predicción del ridge (como en la sub #2).
    sobre='gfs'  : la red corrige el GFS(t) interpolado (C1); su salida se escala por la desviación del
                   residuo Y − GFS en el train (calculada en float64)."""
    fold = None if contexto == "final" else contexto
    val_conj = "test" if contexto == "final" else "val"
    Xa, Ya, ma = D.pedir("train", fold=fold, features=feats, solo_eval=False, lags=lags)
    Xv, Yv, mv = D.pedir(val_conj, fold=fold, features=feats, solo_eval=not todas, lags=lags)

    def ridge(clave, m):
        pos = {k: i for i, k in enumerate(R[f"{clave}_idx"])}
        return R[f"{clave}_P"][[pos[k] for k in m["idx"].to_numpy()]]

    extra_a, extra_v = [], []
    if sobre in ("ridge", "nucleo") or ridge_in:
        ra, rv = ridge(f"{contexto}_trn", ma), ridge(f"{contexto}_val", mv)
    if ridge_in:                                            # ridge normalizado con el train
        mu, sd = ra.reshape(-1, 4).astype(np.float64).mean(0), ra.reshape(-1, 4).astype(np.float64).std(0)
        extra_a.append((ra - mu) / sd); extra_v.append((rv - mu) / sd)
    for R2 in RIDGE_EXTRA:                                  # it. 139: más bases como entrada
        def base2(clave, m, R2=R2):
            pos = {k: i for i, k in enumerate(R2[f"{clave}_idx"])}
            return R2[f"{clave}_P"][[pos[k] for k in m["idx"].to_numpy()]]
        xa, xv = base2(f"{contexto}_trn", ma), base2(f"{contexto}_val", mv)
        mu, sd = xa.reshape(-1, 4).astype(np.float64).mean(0), xa.reshape(-1, 4).astype(np.float64).std(0)
        extra_a.append(((xa - mu) / sd).astype(np.float32)); extra_v.append(((xv - mu) / sd).astype(np.float32))
    if sobre == "gfs":                                      # base = GFS(t) interpolado
        G = D._feature("gfs", "train")[0]
        ba = G[ma["idx"].to_numpy()]
        bv = (D._feature("gfs", "test")[0] if contexto == "final" else G)[mv["idx"].to_numpy()]
        sdr = (Ya - ba).reshape(-1, 4).astype(np.float64).std(0)
    elif sobre == "micromet":                               # J1: GFS interpolado con U, V ajustados al relieve (MicroMet)
        G = D._feature("gfs", "train")[0]
        ba = G[ma["idx"].to_numpy()].copy()
        bv = (D._feature("gfs", "test")[0] if contexto == "final" else G)[mv["idx"].to_numpy()].copy()
        gam = D.calibrar_micromet(ba[::3], Ya[::3])         # γ con el train del contexto (cada 3 h, por memoria)
        print(f"MicroMet ({contexto}): gs, gc, gd = {gam}", flush=True)
        ba[..., 2:4] = D.viento_micromet(ba, *gam); bv[..., 2:4] = D.viento_micromet(bv, *gam)
        sdr = (Ya - ba).reshape(-1, 4).astype(np.float64).std(0)
    elif sobre == "nucleo":                                 # it. 55: GFS con el núcleo lineal del WPS (m12_nucleo_base.py),
        ba, bv = ra, rv                                     # leído por fold del archivo --ridge; salida escalada como "gfs"
        sdr = (Ya - ba).reshape(-1, 4).astype(np.float64).std(0)
    elif sobre == "media":                                  # H (Serifi et al. 2021): predicción directa, base = media del train
        mu = Ya.reshape(-1, 4).astype(np.float64).mean(0).astype(np.float32)
        ba = np.broadcast_to(mu, Ya.shape).copy()
        bv = np.broadcast_to(mu, (len(Xv), *Ya.shape[1:])).copy()
        sdr = Ya.reshape(-1, 4).astype(np.float64).std(0)
    else:
        ba, bv, sdr = ra, rv, np.ones(4)
    if VAPOR:                                               # it. 132: RH → e con la T de cada arreglo (objetivo y base)
        Ya = Ya.copy(); ba = ba.copy(); bv = bv.copy()
        esY = es_hpa(Ya[..., 1].astype(np.float64))
        Ya[..., 0] = (Ya[..., 0] * esY / 100).astype(np.float32)
        ba[..., 0] = (ba[..., 0] * es_hpa(ba[..., 1].astype(np.float64)) / 100).astype(np.float32)
        bv[..., 0] = (bv[..., 0] * es_hpa(bv[..., 1].astype(np.float64)) / 100).astype(np.float32)
        if sobre != "ridge":
            sdr = np.array(sdr, dtype=np.float64); sdr[0] = float((Ya[..., 0] - ba[..., 0]).astype(np.float64).std())
        CONST[0] = float(D.CONST[0] * esY.mean() / 100)     # escala de la pérdida en hPa (≈ c_RH en unidades de e)
        print(f"vapor: c_e {CONST[0].item():.3f} hPa, sdr_e {sdr[0]:.3f}", flush=True)
    if coords:
        g = np.stack(np.meshgrid(np.linspace(-1, 1, 70), np.linspace(-1, 1, 35), indexing="ij"), -1)
        extra_a.append(np.broadcast_to(g, (len(Xa), 70, 35, 2))); extra_v.append(np.broadcast_to(g, (len(Xv), 70, 35, 2)))
    if lead:                                                # C2: horas desde el reinicio del WRF, en [-1, 1]
        for m, ex in ((ma, extra_a), (mv, extra_v)):
            hl = (m["hora_utc"].to_numpy(np.float32) / 23 * 2 - 1)[:, None, None, None]
            ex.append(np.broadcast_to(hl, (len(m), 70, 35, 1)))
    if ctx:                                                 # B2: medias del GFS de la hora en el dominio
        cat = D.catalogo_horas()
        cols = ["u_gfs", "v_gfs", "vel_gfs", "rh_gfs", "t_gfs"]
        ca = cat[cat.conjunto == "train"].set_index("idx").loc[ma["idx"].to_numpy(), cols].to_numpy(np.float64)
        cv = cat[cat.conjunto == ("test" if contexto == "final" else "train")].set_index("idx") \
            .loc[mv["idx"].to_numpy(), cols].to_numpy(np.float64)
        mu, sd = ca.mean(0), ca.std(0) + 1e-6
        extra_a.append(np.broadcast_to(((ca - mu) / sd)[:, None, None, :].astype(np.float32), (len(ma), 70, 35, 5)))
        extra_v.append(np.broadcast_to(((cv - mu) / sd)[:, None, None, :].astype(np.float32), (len(mv), 70, 35, 5)))
    Xa = np.concatenate([Xa] + extra_a, -1).astype(np.float32)
    Xv = np.concatenate([Xv] + extra_v, -1).astype(np.float32)
    # C3: peso por recencia = 0.5 ** (días antes del final del train / vida media), media 1
    w = np.ones(len(ma))
    if vida_media:
        ts = pd.to_datetime(ma["time"], format="%Y%m%d%H")
        w = 0.5 ** (np.asarray((ts.max() - ts) / pd.Timedelta(days=1), dtype=np.float64) / vida_media)
        w = w / w.mean()
    if peso_regimen:                                        # B1: reponderar hacia la mezcla de regímenes del test
        w = w * D.pesos_iw(ma["idx"].to_numpy(), lam=peso_regimen)   # (E1 de Sophia es la misma idea)
        w = w / w.mean()
    t = lambda a: torch.from_numpy(np.ascontiguousarray(np.moveaxis(a, -1, 1))).float()
    out = {"Xa": t(Xa), "Ra": t(Ya - ba), "Xv": t(Xv), "rv": bv, "Yv": Yv, "mv": mv, "ma": ma, "Ga": None, "Gv": None,
           "sdr": torch.tensor(sdr, dtype=torch.float32).view(1, 4, 1, 1),
           "w_rec": torch.from_numpy(w.astype(np.float32)),
           "wv": torch.from_numpy(pesos_viento(Ya, peso_viento)[:, None]) if peso_viento else None,
           "Ba": t(ba[..., 2:4]),                                  # base (ridge/GFS) de U, V en train (S3)
           "eval_a": torch.from_numpy(np.isin(ma["hora_utc"].to_numpy(), D.EVAL_H)),
           "ev": np.isin(mv["hora_utc"].to_numpy(), D.EVAL_H),
           # FiLM con la hora: posiciones de sen/cos de la hora en la entrada (pedir() va primero, los extras después)
           "i_hora": [ma.attrs["canales"].index(c) for c in ("hora_sin", "hora_cos")] if "hora" in feats else [],
           "XT": None, "GT": None}
    if glob:
        l17 = lags17 or lags                               # S0: historia más larga solo en el GFS grueso 17×13
        Ga = gfs_crudo("train", ma["idx"].to_numpy(), l17)
        Gv = gfs_crudo("test" if contexto == "final" else "train", mv["idx"].to_numpy(), l17)
        mu = Ga.astype(np.float64).mean((0, 2, 3), keepdims=True); sd = Ga.astype(np.float64).std((0, 2, 3), keepdims=True) + 1e-6
        out["Ga"] = torch.from_numpy(((Ga - mu) / sd).astype(np.float32))
        out["Gv"] = torch.from_numpy(((Gv - mu) / sd).astype(np.float32))
    if dann_obj:
        # DANN: entradas del dominio objetivo SIN etiquetas. 'test' = GFS de jul–ago (en la CV también: es el cambio que
        # interesa); 'val' = el bloque val del fold (simulación con un cambio pequeño). TODAS las horas: si el objetivo
        # tuviera solo las 8 evaluadas y el train las 24, el clasificador separaría por la hora y DANN borraría esa
        # información. Normalización: la misma del train del contexto (ma.attrs['norm']), canal por canal.
        conj_t = "test" if (dann_obj == "test" or contexto == "final") else "val"
        Xt, _, mt = D.pedir(conj_t, fold=None if conj_t == "test" else fold, features=feats, solo_eval=False,
                            normalizar=False, lags=lags)
        nrm = ma.attrs["norm"]
        for j, cn in enumerate(mt.attrs["canales"]):
            if cn in nrm:
                Xt[..., j] = (Xt[..., j] - nrm[cn][0]) / nrm[cn][1]
        if coords:
            g = np.stack(np.meshgrid(np.linspace(-1, 1, 70), np.linspace(-1, 1, 35), indexing="ij"), -1)
            Xt = np.concatenate([Xt, np.broadcast_to(g, (len(Xt), 70, 35, 2))], -1)
        assert Xt.shape[-1] == Xa.shape[-1], f"DANN: {Xt.shape[-1]} canales en el objetivo vs {Xa.shape[-1]} en el train"
        out["XT"] = t(Xt.astype(np.float32))
        if glob:
            Gt = gfs_crudo("test" if conj_t == "test" else "train", mt["idx"].to_numpy(), l17)
            out["GT"] = torch.from_numpy(((Gt - mu) / sd).astype(np.float32))
        print(f"DANN ({contexto}): dominio objetivo = {conj_t}, {len(Xt)} horas sin etiquetas", flush=True)
    if pseudo:                                             # pseudo-etiquetas (Noisy Student, Xie et al. 2020)
        # Las horas evaluadas del bloque val/test entran al entrenamiento con la predicción de un maestro como objetivo.
        # Solo usa las ENTRADAS del val/test (GFS); el maestro nunca vio el objetivo de ese bloque.
        Z = np.load(pseudo if os.path.isabs(pseudo) else os.path.join(AQUI, pseudo))
        conj = "test" if contexto == "final" else "train"
        pos = {int(k): i for i, k in enumerate(Z[f"idx_{conj}"])}
        iv = mv["idx"].to_numpy()
        sel = np.array([int(k) in pos for k in iv]) & np.isin(mv["hora_utc"].to_numpy(), D.EVAL_H)
        Pt = Z[f"P_{conj}"][[pos[int(k)] for k in iv[sel]]].astype(np.float32)
        st = torch.from_numpy(sel)
        out["Xa"] = torch.cat([out["Xa"], out["Xv"][st]])
        out["Ra"] = torch.cat([out["Ra"], t(Pt - bv[sel])])
        out["Ba"] = torch.cat([out["Ba"], t(bv[sel][..., 2:4])])
        out["w_rec"] = torch.cat([out["w_rec"], torch.full((int(sel.sum()),), float(pseudo_peso))])
        out["eval_a"] = torch.cat([out["eval_a"], torch.ones(int(sel.sum()), dtype=torch.bool)])
        if out["Ga"] is not None:
            out["Ga"] = torch.cat([out["Ga"], out["Gv"][st]])
        m1, m2 = ma.copy(), mv[sel].copy()
        m1.attrs, m2.attrs = {}, {}                          # attrs con arreglos: pandas no los puede comparar al unir
        out["ma"] = pd.concat([m1, m2], ignore_index=True); out["ma"].attrs = ma.attrs
        print(f"pseudo-etiquetas: {int(sel.sum())} horas de {conj} ({contexto}) con peso {pseudo_peso} "
              f"(train real: {len(ma)} horas)", flush=True)
    return out


# ----------------------------------------------------------------------------- entrenamiento
def entrenar(Dt, args, semilla, evaluar=True):
    torch.manual_seed(semilla); np.random.seed(semilla)
    torch.backends.cudnn.benchmark = False; torch.backends.cudnn.deterministic = True
    Xa, Ra = Dt["Xa"].to(DEV), Dt["Ra"].to(DEV)
    Xv = Dt["Xv"].to(DEV)
    sdr = Dt["sdr"].to(DEV)
    Wa = ((1.0 + (args.peso_eval - 1.0) * Dt["eval_a"].float()) * Dt["w_rec"]).to(DEV)
    usar_w = args.peso_eval != 1 or bool(args.vida_media) or bool(args.peso_regimen) or bool(getattr(args, "peso_fuerte", 0)) \
        or bool(getattr(args, "pseudo", "")) or bool(getattr(args, "horas_sigma", 0))
    Wv = Dt["wv"].to(DEV) if Dt.get("wv") is not None else None
    Raux = Dt["Raux"].to(DEV) if Dt.get("Raux") is not None else None
    DEMn = None
    if getattr(args, "aux_relieve", 0):
        z = torch.from_numpy(D.cargar()["dem"].astype(np.float32))
        DEMn = ((z - z.mean()) / z.std()).to(DEV)[None]
    Ga = Dt["Ga"].to(DEV) if Dt["Ga"] is not None else None
    Gv = Dt["Gv"].to(DEV) if Dt["Gv"] is not None else None
    n_glob = int(np.prod(Ga.shape[1:])) if (Ga is not None and args.glob) else 0
    ncl = getattr(args, "ncl", 0.0)
    plana = getattr(args, "plana", 0)
    fno = [int(v) for v in getattr(args, "fno", "").split(",") if v]
    if getattr(args, "vit", ""):                              # it. 238: ViT-S/14 de DINOv2 (pesos públicos de Meta)
        net = UNetViT(Xa.shape[1], var=args.vit, preentrenado=not args.sin_preentreno, drop=args.drop,
                      n_static=args.static, n_gfs17=args.gfs17, c_gfs17=0 if Ga is None else Ga.shape[1],
                      dann=bool(getattr(args, "dann", 0.0)), lc=getattr(args, "lc", 0),
                      fichas=tuple(int(v) for v in args.vit_fichas.split(",")),
                      p_sd=args.cnx_sd if getattr(args, "cnx_sd", None) is not None else 0.1,
                      **({"n_aux": n_aux_de(args)} if n_aux_de(args) else {})).to(DEV)
    elif getattr(args, "convnext", "") or getattr(args, "swin", "") or getattr(args, "effnet", "") or getattr(args, "vgg", ""):
        net = (UNetSwin if args.swin else UNetEffNet if args.effnet else UNetVGG if args.vgg else UNetConvNeXt)(   # it. 235–241
                           Xa.shape[1], var=args.swin or args.effnet or args.vgg or args.convnext, preentrenado=not args.sin_preentreno, drop=args.drop,
                           n_static=args.static, n_gfs17=args.gfs17, c_gfs17=0 if Ga is None else Ga.shape[1],
                           dann=bool(getattr(args, "dann", 0.0)), lc=getattr(args, "lc", 0),
                           escala=getattr(args, "rn_escala", 2), p_sd=args.cnx_sd if getattr(args, "cnx_sd", None) is not None else (0.2 if (args.swin or args.effnet) else 0.1),
                           **({"n_aux": n_aux_de(args)} if n_aux_de(args) else {})).to(DEV)
    elif getattr(args, "sr", ""):                             # it. 272: red de superresolución EDSR preentrenada
        net = UNetEDSR(Xa.shape[1], var=args.sr, preentrenado=not args.sin_preentreno, drop=args.drop,
                       canales=getattr(args, "sr_canales", 64), bloques=getattr(args, "sr_bloques", 16),
                       n_static=args.static, n_gfs17=args.gfs17, c_gfs17=0 if Ga is None else Ga.shape[1],
                       dann=bool(getattr(args, "dann", 0.0)), lc=getattr(args, "lc", 0),
                       **({"n_aux": n_aux_de(args)} if n_aux_de(args) else {})).to(DEV)
    elif getattr(args, "resnet", 0):                          # it. 217: codificador ResNet preentrenado (ImageNet)
        net = UNetResNet(Xa.shape[1], prof=args.resnet, preentrenado=not args.sin_preentreno, drop=args.drop,
                         n_static=args.static, n_gfs17=args.gfs17, c_gfs17=0 if Ga is None else Ga.shape[1],
                         dann=bool(getattr(args, "dann", 0.0)), lc=getattr(args, "lc", 0),
                         escala=getattr(args, "rn_escala", 2), pesos=getattr(args, "rn_pesos", "tv"),
                         dec_tipo=getattr(args, "rn_dec", "unet"),
                         **({"n_aux": n_aux_de(args)} if n_aux_de(args) else {})).to(DEV)
    elif fno:
        net = FNO2d(Xa.shape[1], ancho=fno[0], m1=fno[1], m2=fno[2], capas=fno[3], drop=args.drop, n_static=args.static,
                    n_gfs17=args.gfs17, c_gfs17=0 if Ga is None else Ga.shape[1],
                    dann=bool(getattr(args, "dann", 0.0)), lc=getattr(args, "lc", 0)).to(DEV)
    else:
        dann, film = getattr(args, "dann", 0.0), getattr(args, "film_hora", False)
        extra = {"film_hora": Dt["i_hora"] if film else None, "dann": bool(dann)} if (dann or film) else {}
        net = (ParNCL if ncl else (lambda *a_, **k_: RedPlana(*a_, n_bloques=plana, **k_)) if plana else UNet)(Xa.shape[1], base=args.base, drop=args.drop, n_glob=n_glob, n_static=args.static,
                                    n_gfs17=args.gfs17, c_gfs17=0 if Ga is None else Ga.shape[1],
                                    n_atencion=getattr(args, "atencion", 0),
                                    **({"n_aux": n_aux_de(args)} if n_aux_de(args) else {}),
                                    **({"lc": args.lc} if getattr(args, "lc", 0) else {}), **extra).to(DEV)
    dann = getattr(args, "dann", 0.0)
    if dann:                                                  # DANN: pool del dominio objetivo y su propio generador
        XT = Dt["XT"].to(DEV); GT = None if Dt["GT"] is None else Dt["GT"].to(DEV)
        g_dom = torch.Generator(device="cpu").manual_seed(10_000 + semilla)   # no altera el orden de los lotes
        n_lotes = int(np.ceil(len(Xa) / args.lote))
    grupos = net.grupos_lr(args.lr, args.lr_enc) if hasattr(net, "grupos_lr") else None   # it. 217
    opt = torch.optim.AdamW(grupos or net.parameters(), lr=args.lr, weight_decay=args.wd)
    pasos = args.epocas * int(np.ceil(len(Xa) / args.lote))
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=[q["lr"] for q in grupos] if grupos else args.lr,
                                              total_steps=pasos, pct_start=0.1)
    g = torch.Generator(device="cpu").manual_seed(semilla)
    ema = None
    if args.ema > 0:                                  # promedio exponencial de los pesos (M9)
        ema = torch.optim.swa_utils.AveragedModel(
            net, multi_avg_fn=torch.optim.swa_utils.get_ema_multi_avg_fn(args.ema))
    curva = []
    swa_acc, swa_n = None, 0                                  # it. 141: promedio de pesos desde --swa-desde
    usar_vd = getattr(args, "perdida_viento", "") == "vel_dir"
    Ba = Dt["Ba"].to(DEV) if usar_vd else None
    amp = getattr(args, "amp", False) and DEV != "cpu"
    trial = getattr(args, "trial", None)                     # Optuna (m5): reporte y poda por época
    cmix, rho = getattr(args, "cmixup", 0.0), getattr(args, "sam", 0.0)
    if (cmix or rho) and (ncl or usar_vd or Wv is not None or n_aux_de(args)):
        raise SystemExit("--cmixup / --sam solo con la pérdida estándar (sin --ncl, vel_dir, --peso-viento ni tareas auxiliares)")
    if cmix:                                                  # J2 · C-Mixup (Yao et al. 2022): pareja con objetivo parecido
        z = (Ra.mean((2, 3)) / CONST.to(DEV)).double()      # media del dominio del residuo (físico) / c_v: (n, 4)
        z = z * MASCARA_VARS.to(DEV).double()
        P_mix = torch.exp(-torch.cdist(z, z) ** 2 / (2 * cmix ** 2)).float()
        P_mix.fill_diagonal_(0)
        P_mix = P_mix / P_mix.sum(1, keepdim=True).clamp_min(1e-12)
        beta = torch.distributions.Beta(torch.tensor(args.cmixup_alfa), torch.tensor(args.cmixup_alfa))
    for ep in range(args.epocas):
        net.train()
        perm = torch.randperm(len(Xa), generator=g).to(DEV)
        ld_ep = []                                            # DANN: pérdida de dominio de la época
        for i in range(0, len(Xa), args.lote):
            b = perm[i:i + args.lote]
            xb = Xa[b]
            if args.ruido > 0:                        # aumentación: ruido gaussiano en las entradas
                xb = xb + args.ruido * torch.randn_like(xb)
            if cmix or rho:                           # J2 / J3: rama estándar con C-Mixup y/o SAM
                gb, rb, wb = (None if Ga is None else Ga[b]), Ra[b], (Wa[b] if usar_w else None)
                if cmix:
                    j = torch.multinomial(P_mix[b], 1).squeeze(1)
                    lam = beta.sample((len(b),)).to(DEV)
                    l4 = lam.view(-1, 1, 1, 1)
                    xb = l4 * xb + (1 - l4) * Xa[j]
                    rb = l4 * rb + (1 - l4) * Ra[j]
                    if gb is not None:
                        gb = l4 * gb + (1 - l4) * Ga[j]
                    if wb is not None:
                        wb = lam * wb + (1 - lam) * Wa[j]

                def calc():
                    with torch.autocast(DEV, dtype=torch.float16, enabled=amp):
                        o = net(xb, gb)
                    return perdida(o.float()[:, :4] * sdr, rb, wb)

                loss = calc()
                opt.zero_grad(set_to_none=True); loss.backward()
                if rho:                               # SAM (Foret et al. 2021): gradiente en el peor vecino de radio ρ
                    ps = [p for p in net.parameters() if p.grad is not None]
                    nrm = torch.norm(torch.stack([p.grad.norm(2) for p in ps]), 2) + 1e-12
                    eps = []
                    with torch.no_grad():
                        for p in ps:
                            e = rho * p.grad / nrm; p.add_(e); eps.append(e)
                    opt.zero_grad(set_to_none=True); calc().backward()
                    with torch.no_grad():
                        for p, e in zip(ps, eps):
                            p.sub_(e)
                nn.utils.clip_grad_norm_(net.parameters(), 1.0)
                opt.step(); sch.step()
                if ema is not None:
                    ema.update_parameters(net)
                continue
            if ncl:                                   # I5: Σ pérdidas − λ · desacuerdo del par (MSE / c², vars activas)
                o1, o2 = net.ambos(xb, None if Ga is None else Ga[b])
                o1, o2 = o1 * sdr, o2 * sdr
                div = (((o1 - o2) / 2) ** 2).mean((0, 2, 3)) / CONST.to(DEV) ** 2
                loss = (perdida(o1, Ra[b], Wa[b] if usar_w else None) + perdida(o2, Ra[b], Wa[b] if usar_w else None)
                        - ncl * (div * MASCARA_VARS.to(DEV)).sum())
                out = (o1 + o2) / 2
            else:
                with torch.autocast(DEV, dtype=torch.float16, enabled=amp):
                    out = net(xb, None if Ga is None else Ga[b], con_cuello=True) if dann else \
                        net(xb, None if Ga is None else Ga[b])
                if dann:
                    out, cu = out
                out = out.float()
                aux, out = out[:, 4:], out[:, :4] * sdr
                loss = perdida(out, Ra[b], Wa[b] if usar_w else None, None if Wv is None else Wv[b])
                if dann:                                  # DANN: clasificador de dominio con inversión de gradiente
                    p_ = (ep * n_lotes + i // args.lote) / (args.epocas * n_lotes)
                    lam = dann * (2 / (1 + np.exp(-10 * p_)) - 1)          # rampa de Ganin et al. (2016): 0 -> λ
                    jt = torch.randint(len(XT), (len(b),), generator=g_dom).to(DEV)
                    with torch.autocast(DEV, dtype=torch.float16, enabled=amp):
                        ct = net.cuello(XT[jt], None if GT is None else GT[jt])
                    zs = net.dom(InvGrad.apply(cu.float().mean((2, 3)), lam))
                    zt = net.dom(InvGrad.apply(ct.float().mean((2, 3)), lam))
                    ld = 0.5 * (F.binary_cross_entropy_with_logits(zs, torch.zeros_like(zs)) +
                                F.binary_cross_entropy_with_logits(zt, torch.ones_like(zt)))
                    loss = loss + ld
                    ld_ep.append(ld.detach())
                if aux.shape[1]:                          # A (plan v6): tareas auxiliares
                    k = 0
                    if args.aux_t:                        # residuo de t−1 y t+1 (misma pérdida alineada con el juez)
                        Rx = Raux[b]
                        loss = loss + args.aux_t * 0.5 * (perdida(aux[:, 0:4] * sdr, Rx[:, 0:4]) +
                                                          perdida(aux[:, 4:8] * sdr, Rx[:, 4:8]))
                        k = 8
                    if args.aux_relieve:                  # reconstruir el relieve normalizado (Sha et al. 2020)
                        loss = loss + args.aux_relieve * ((aux[:, k] - DEMn) ** 2).mean()
            if usar_vd:
                loss = loss + perdida_vel_dir(out[:, 2:4], Ra[b][:, 2:4], Ba[b], args.lam_vel, args.lam_dir)
            opt.zero_grad(set_to_none=True); loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step(); sch.step()
            if ema is not None:
                ema.update_parameters(net)
        swa_d = getattr(args, "swa_desde", 0)
        if swa_d and ep + 1 >= swa_d and ((ep + 1 - swa_d) % 5 == 0 or ep + 1 == args.epocas):
            m_ = net if ema is None else ema.module           # it. 141: instantánea cada 5 épocas desde swa_desde
            sd_ = {k: v.detach().double().clone() for k, v in m_.state_dict().items()}
            if swa_acc is None:
                swa_acc, swa_n = sd_, 1
            else:
                for k in swa_acc:
                    swa_acc[k] += sd_[k]
                swa_n += 1
        if evaluar and (ep + 1) % args.cada == 0 or ep + 1 == args.epocas:
            if Dt["Yv"] is not None:
                P = predecir(net if ema is None else ema.module, Xv, Dt["rv"], Gv, sdr)
                curva.append((ep + 1, D.score(P[Dt["ev"]], Dt["Yv"][Dt["ev"]])["score_oficial"]))
                if trial is not None:
                    import optuna
                    trial.report(curva[-1][1], ep + 1)
                    if trial.should_prune():
                        raise optuna.TrialPruned()
    af = getattr(args, "ajuste_fino", "")
    if af:                                                    # it. 85: ajuste fino con los últimos días del train
        dias_af, ep_af, lr_af = af.split(","); dias_af, ep_af, lr_af = float(dias_af), int(ep_af), float(lr_af)
        ts = pd.to_datetime(Dt["ma"]["time"].to_numpy(), format="%Y%m%d%H")
        edad = np.asarray((ts.max() - ts) / pd.Timedelta(days=1), dtype=np.float64)
        rec = torch.from_numpy(np.where(edad < dias_af)[0]).to(DEV)
        for grupo in opt.param_groups:
            grupo["lr"] = lr_af
        for ep in range(ep_af):
            net.train()
            perm = rec[torch.randperm(len(rec), generator=g).to(DEV)]
            for i in range(0, len(perm), args.lote):
                b = perm[i:i + args.lote]
                with torch.autocast(DEV, dtype=torch.float16, enabled=amp):
                    out = net(Xa[b], None if Ga is None else Ga[b])
                loss = perdida(out.float()[:, :4] * sdr, Ra[b], Wa[b] if usar_w else None, None if Wv is None else Wv[b])
                opt.zero_grad(set_to_none=True); loss.backward()
                nn.utils.clip_grad_norm_(net.parameters(), 1.0)
                opt.step()
                if ema is not None:
                    ema.update_parameters(net)
        if evaluar and Dt["Yv"] is not None:
            P = predecir(net if ema is None else ema.module, Xv, Dt["rv"], Gv, sdr)
            curva.append((f"af{ep_af}", D.score(P[Dt["ev"]], Dt["Yv"][Dt["ev"]])["score_oficial"]))
    if dann and ld_ep:                                        # ln 2 = 0.693: el clasificador ya no distingue los dominios
        print(f"  DANN λ={dann} (semilla {semilla}): pérdida de dominio en la última época "
              f"{torch.stack(ld_ep).mean().item():.3f} (ln 2 = 0.693)", flush=True)
    if swa_acc is not None and swa_n > 1:                    # it. 141: modelo con los pesos promediados
        import copy
        m_ = copy.deepcopy(net if ema is None else ema.module)
        ref = m_.state_dict()
        m_.load_state_dict({k: (swa_acc[k] / swa_n).to(ref[k].dtype) for k in ref})
        if evaluar and Dt["Yv"] is not None:
            P = predecir(m_, Xv, Dt["rv"], Gv, sdr)
            curva.append((f"swa{swa_n}", D.score(P[Dt["ev"]], Dt["Yv"][Dt["ev"]])["score_oficial"]))
        return m_, curva
    return (net if ema is None else ema.module), curva


def entrenar_rec(Dt, args, semilla, evaluar=True):
    """I1: como entrenar(), pero cada muestra es un día (24 horas en orden desde las 00 UTC); lote = --lote-dias días."""
    torch.manual_seed(semilla); np.random.seed(semilla)
    torch.backends.cudnn.benchmark = False; torch.backends.cudnn.deterministic = True
    Xa, Ra, sdr = Dt["Xa"].to(DEV), Dt["Ra"].to(DEV), Dt["sdr"].to(DEV)
    Ga = Dt["Ga"].to(DEV) if Dt["Ga"] is not None else None
    S, Mk = secuencias(Dt["ma"])
    S_t, Mk_t = torch.from_numpy(S).to(DEV), torch.from_numpy(Mk.astype(np.float32)).to(DEV)
    net = UNetGRU(Xa.shape[1], base=args.base, drop=args.drop, n_static=args.static,
                  n_gfs17=args.gfs17, c_gfs17=0 if Ga is None else Ga.shape[1]).to(DEV)
    opt = torch.optim.AdamW(net.parameters(), lr=args.lr, weight_decay=args.wd)
    ld = args.lote_dias
    pasos = args.epocas * int(np.ceil(len(S) / ld))
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=args.lr, total_steps=pasos, pct_start=0.1)
    g = torch.Generator(device="cpu").manual_seed(semilla)
    ema = None
    if args.ema > 0:
        ema = torch.optim.swa_utils.AveragedModel(
            net, multi_avg_fn=torch.optim.swa_utils.get_ema_multi_avg_fn(args.ema))
    curva = []
    for ep in range(args.epocas):
        net.train()
        perm = torch.randperm(len(S), generator=g).to(DEV)
        for i in range(0, len(S), ld):
            b = perm[i:i + ld]; fil = S_t[b].reshape(-1)
            xb = Xa[fil].view(len(b), 24, *Xa.shape[1:])
            gb = None if Ga is None else Ga[fil].view(len(b), 24, *Ga.shape[1:])
            out = net(xb, gb) * sdr
            loss = perdida(out, Ra[fil], Mk_t[b].reshape(-1))
            opt.zero_grad(set_to_none=True); loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step(); sch.step()
            if ema is not None:
                ema.update_parameters(net)
        if evaluar and ((ep + 1) % args.cada == 0 or ep + 1 == args.epocas) and Dt["Yv"] is not None:
            P = predecir_rec(net if ema is None else ema.module, Dt)
            ev = Dt["ev"]
            curva.append((ep + 1, D.score(P[ev], Dt["Yv"][ev])["score_oficial"]))
    return (net if ema is None else ema.module), curva


@torch.no_grad()
def predecir_rec(net, Dt):
    """I1: predice el val/test día por día (las 24 horas en orden) y devuelve las horas reales, en el orden de Dt."""
    net.eval()
    Xv = Dt["Xv"].to(DEV); Gv = None if Dt["Gv"] is None else Dt["Gv"].to(DEV)
    sdr = Dt["sdr"].to(DEV)
    S, Mk = secuencias(Dt["mv"])
    res = np.zeros((len(Xv), 4, 70, 35), np.float32)
    for d_ in range(len(S)):
        fil = torch.from_numpy(S[d_]).to(DEV)
        o = (net(Xv[fil][None], None if Gv is None else Gv[fil][None]) * sdr).cpu().numpy()
        res[S[d_][Mk[d_]]] = o[Mk[d_]]
    return D.recorte_fisico(a_rh(Dt["rv"] + np.moveaxis(res, 1, -1)))


@torch.no_grad()
def predecir(net, Xv, rv, Gv=None, sdr=None):
    """Predicción = base (ridge o GFS) + corrección de la red × sdr, con recorte físico."""
    net.eval()
    sdr = torch.ones(1, 4, 1, 1, device=Xv.device) if sdr is None else sdr.to(Xv.device)
    res = torch.cat([net(Xv[i:i + 64], None if Gv is None else Gv[i:i + 64])[:, :4] * sdr
                     for i in range(0, len(Xv), 64)]).cpu().numpy()
    return D.recorte_fisico(a_rh(rv + np.moveaxis(res, 1, -1)))


def desplazar_gfs(dy=0.0, dx=0.0):
    """I3 (TTA): corre el GFS crudo 17×13 de train y test `dy` celdas en latitud y `dx` en longitud (interpolación
    bilineal, bordes repetidos) y borra las features cacheadas para que se recalculen. Los estadísticos de
    normalización (claves "_N") se conservan: la entrada desplazada se normaliza igual que la original.
    desplazar_gfs(0, 0) restaura el GFS original."""
    from scipy.ndimage import shift as nd_shift
    d = D._datos()
    if "_X0" not in d:
        d["_X0"] = (d["Xtr"], d["Xte"])
    f = (lambda X: X) if dy == 0 and dx == 0 else \
        (lambda X: nd_shift(X, (0, dy, dx, 0), order=1, mode="nearest").astype(np.float32))
    d["Xtr"], d["Xte"] = (f(X) for X in d["_X0"])
    for k in [k for k in d if isinstance(k, tuple) and k[0] == "_F"]:
        del d[k]


def predecir_tta(nets, contexto, R, feats, a, kw, P0, sdr, delta):
    """I3: promedio de la predicción original P0 (ya promediada entre semillas) y las 4 con el GFS desplazado
    ±delta celdas en latitud y longitud."""
    acc = [P0]
    for dy, dx in ((delta, 0), (-delta, 0), (0, delta), (0, -delta)):
        desplazar_gfs(dy, dx)
        Dd = preparar(contexto, R, feats, a.ridge_in, a.coords, a.glob or a.gfs17 > 0, **kw)
        Gv = None if Dd["Gv"] is None else Dd["Gv"].to(DEV)
        acc.append(np.mean([predecir(n, Dd["Xv"].to(DEV), Dd["rv"], Gv, sdr) for n in nets], 0))
        del Dd, Gv; torch.cuda.empty_cache()
    desplazar_gfs(0, 0)
    return np.mean(acc, 0)


def parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feats", default="gfs_ventana,dem,hora")
    ap.add_argument("--ridge-in", action="store_true")
    ap.add_argument("--coords", action="store_true")
    ap.add_argument("--glob", action="store_true", help="rama global con el GFS completo 17×13 (FiLM)")
    ap.add_argument("--epocas", type=int, default=40)
    ap.add_argument("--lote", type=int, default=16)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--wd", type=float, default=1e-4)
    ap.add_argument("--base", type=int, default=48)
    ap.add_argument("--drop", type=float, default=0.1)
    ap.add_argument("--cada", type=int, default=5, help="evaluar val cada N épocas (solo para la curva)")
    ap.add_argument("--semillas", default="0")
    ap.add_argument("--vars", default="RH,T,U,V", help="variables que entran en la pérdida (especialista)")
    ap.add_argument("--peso-eval", type=float, default=1.0, help="peso de las horas evaluadas (00,03,…,21) en la pérdida")
    ap.add_argument("--ruido", type=float, default=0.0, help="σ del ruido gaussiano en entradas (entrenamiento)")
    ap.add_argument("--ema", type=float, default=0.0, help="decaimiento EMA de pesos (p. ej. 0.999); 0 = sin EMA")
    ap.add_argument("--sobre", default="ridge", choices=["ridge", "gfs", "media", "micromet", "nucleo"],
                    help="qué corrige la red (C1); 'media' = predicción directa (H); 'micromet' = GFS con viento ajustado al relieve (J1)")
    ap.add_argument("--cmixup", type=float, default=0.0,
                    help="J2: ancho de banda σ de C-Mixup (Yao et al. 2022) sobre la media del dominio de Y/c_v; 0 = sin mixup")
    ap.add_argument("--cmixup-alfa", type=float, default=2.0, help="J2: λ ~ Beta(α, α)")
    ap.add_argument("--sam", type=float, default=0.0, help="J3: radio ρ de Sharpness-Aware Minimization (Foret et al. 2021); 0 = sin SAM")
    ap.add_argument("--dann", type=float, default=0.0,
                    help="papers_2026 D.1: λ máximo de la inversión de gradiente (DANN, Ganin et al. 2016); 0 = sin DANN")
    ap.add_argument("--convnext", default="", choices=["", "t"],
                    help="it. 235: U-Net con codificador ConvNeXt-Tiny preentrenado en ImageNet ('' = no)")
    ap.add_argument("--cnx-sd", type=float, default=None, help="it. 235: profundidad estocástica máxima (ConvNeXt 0.1, Swin 0.2)")
    ap.add_argument("--swin", default="", choices=["", "t"], help="it. 236: U-Net con codificador Swin-T preentrenado ('' = no)")
    ap.add_argument("--effnet", default="", choices=["", "b0"], help="it. 237: U-Net con codificador EfficientNet-B0 preentrenado")
    ap.add_argument("--vit", default="", choices=["", "s14"], help="it. 238: codificador ViT-S/14 de DINOv2 preentrenado")
    ap.add_argument("--vgg", default="", choices=["", "11", "16"], help="it. 241: U-Net con codificador VGG-BN preentrenado")
    ap.add_argument("--vit-fichas", default="18,10", help="it. 238: grilla de fichas del ViT (alto,ancho)")
    ap.add_argument("--rn-escala", type=int, default=2, choices=[1, 2, 3, 4],
                    help="it. 234: escala de la entrada de la ResNet (2 = duplicada, la de 217/225; 1 = sin duplicar)")
    ap.add_argument("--sr-canales", type=int, default=64, help="it. 285: canales de la red residual a resolución completa")
    ap.add_argument("--sr-bloques", type=int, default=16, help="it. 284: bloques residuales de la red a resolución completa")
    ap.add_argument("--sr", default="", choices=["", "edsr", "edsr4", "dncnn"], help="it. 272: red de superresolución EDSR preentrenada")
    ap.add_argument("--rn-dec", default="unet", choices=["unet", "fpn"], help="it. 256: decodificador de la ResNet")
    ap.add_argument("--rn-pesos", default="tv", choices=["tv", "a1", "gluon", "swsl"],
                    help="it. 248: origen de los pesos preentrenados (tv = torchvision; a1/gluon/swsl = timm en Hugging Face)")
    ap.add_argument("--resnet", type=int, default=0, choices=[0, 18, 34, 50, 121],
                    help="it. 217: U-Net con codificador ResNet-18/34 preentrenado en ImageNet (0 = U-Net propia)")
    ap.add_argument("--sin-preentreno", action="store_true", help="it. 217 (control): la misma ResNet con pesos al azar")
    ap.add_argument("--lr-enc", type=float, default=1.0, help="it. 217: tasa del codificador = lr-enc · lr")
    ap.add_argument("--dann-objetivo", default="test", choices=["test", "val"],
                    help="dominio objetivo sin etiquetas: GFS del test (jul–ago) o el bloque val del fold (simulación)")
    ap.add_argument("--film-hora", action="store_true",
                    help="papers_2026 D.3: FiLM del codificador con sen/cos de la hora UTC (requiere el feature 'hora')")
    ap.add_argument("--ridge", default=RIDGE24, help="archivo del ridge de 24 h (p. ej. oof/ridge_M1w_24h.npz)")
    ap.add_argument("--lead", action="store_true", help="canal h/23 de horas desde el reinicio del WRF (C2)")
    ap.add_argument("--static", type=int, default=0, help="canales del mapa estático aprendido (C4)")
    ap.add_argument("--gfs17", type=int, default=0, help="B3: canales del codificador convolucional del GFS 17×13")
    ap.add_argument("--contexto", action="store_true", help="B2: medias del GFS de la hora como mapas constantes")
    ap.add_argument("--peso-regimen", type=float, default=None, help="B1: λ de los pesos de importancia por régimen")
    ap.add_argument("--pred-todas", action="store_true", help="8.4: predecir y guardar todas las horas del val/test")
    ap.add_argument("--vida-media", type=float, default=None, help="días; pondera por recencia la pérdida (C3)")
    ap.add_argument("--peso-viento", type=float, default=0.0,
                    help="E2: α del peso por rareza de la velocidad real en U, V (DenseLoss); 0 = sin peso")
    ap.add_argument("--perdida-viento", default="", choices=["", "vel_dir"],
                    help="S3: añade RMSE de la velocidad y error de dirección (Dupuy et al. 2023)")
    ap.add_argument("--lam-vel", type=float, default=0.5, help="peso del término de velocidad (S3)")
    ap.add_argument("--lam-dir", type=float, default=0.5, help="peso del término de dirección (S3)")
    ap.add_argument("--amp", action="store_true", help="autocast float16 en el forward (MPS/CUDA)")
    ap.add_argument("--lags", default="-2,-1,0,1,2", help="lags del GFS (C7: -2,-1,0 = sin horas futuras)")
    ap.add_argument("--lags17", default="", help="S0: lags SOLO del GFS grueso 17×13 (p. ej. -6,-4,-2,-1,0,1,2)")
    ap.add_argument("--fno", default="", help="pista 2: FNO 'ancho,m1,m2,capas' (p. ej. 32,12,10,4) en vez de la U-Net")
    ap.add_argument("--aux-t", type=float, default=0.0, help="A (plan v6): peso de la tarea auxiliar t−1 y t+1")
    ap.add_argument("--aux-relieve", type=float, default=0.0, help="A (plan v6): peso de la tarea auxiliar de relieve")
    ap.add_argument("--plana", type=int, default=0, help="red plana de alta resolución con N bloques (en vez de la U-Net)")
    ap.add_argument("--horas-ent", default="", help="especialista por hora: entrena solo con horas UTC 'a-b' (p. ej. 4-14)")
    ap.add_argument("--horas-sigma", type=float, default=0.0, help="con --horas-ent: pesos gaussianos por hora (σ en horas)")
    ap.add_argument("--horas-centro", type=float, default=3.0, help="centro (hora UTC) de los pesos gaussianos")
    ap.add_argument("--peso-fuerte", type=float, default=0.0, help="especialista por régimen: peso de las horas de viento fuerte")
    ap.add_argument("--zona", default="", help="especialista por zona: 'oeste' o 'este' (la pérdida solo cuenta esa vertiente)")
    ap.add_argument("--ajuste-fino", default="", help="it. 85: 'dias,epocas,lr': tras el entrenamiento, épocas extra "
                    "con lr constante solo con los últimos `dias` del train (deriva estacional; el test viene después)")
    ap.add_argument("--lc", type=int, default=0, help="it. 62: cabeza lineal local con las lc×lc celdas GFS vecinas (requiere --gfs17); "
                    "negativo (it. 70) = cruzada, cada variable desde las 4 variables vecinas")
    ap.add_argument("--atencion", type=int, default=0, help="A1: bloques de autoatención en el cuello de la U-Net")
    ap.add_argument("--bolsas", type=int, default=0,
                    help="A2: bagging por bloques de tiempo; la semilla s deja fuera el bloque s %% n (n = --bolsas)")
    ap.add_argument("--bolsa-sin-ultimo", action="store_true",
                    help="A2b: la semilla s deja fuera el bloque s %% (n−1): nunca el más reciente")
    ap.add_argument("--ncl", type=float, default=0.0, help="I5: λ del aprendizaje de correlación negativa (par de U-Net)")
    ap.add_argument("--recurrente", action="store_true", help="I1: U-Net + ConvGRU que recorre el día desde las 00 UTC")
    ap.add_argument("--lote-dias", type=int, default=2, help="I1: días por lote (cada día = 24 horas)")
    ap.add_argument("--tta", default="", help="I3: deltas en celdas del GFS para el TTA desplazado, p. ej. 0.125,0.25")
    ap.add_argument("--guardar-folds", action="store_true", help="guarda los pesos de cada fold y semilla en models/")
    ap.add_argument("--pseudo", default="", help="pseudo-etiquetas: .npz con idx_{train,test} y P_{train,test} de un maestro")
    ap.add_argument("--pseudo-peso", type=float, default=1.0, help="peso de cada hora pseudo-etiquetada en la pérdida")
    ap.add_argument("--folds", default="F1,F2,F3")
    ap.add_argument("--final", action="store_true", help="además entrena con todo el train y predice el test")
    ap.add_argument("--nombre", default="unet_M7")
    ap.add_argument("--swa-desde", type=int, default=0, help="it. 141: promedia los pesos (EMA) cada 5 épocas desde esta época")
    ap.add_argument("--ridge-extra", default="", help="it. 139: bases de 24 h extra como entrada, separadas por comas")
    ap.add_argument("--vapor", action="store_true", help="it. 132: entrena la RH como presión de vapor (vuelve con la T predicha)")
    return ap


def main():
    a = parser().parse_args()
    if a.recurrente:                                     # I1 necesita las 24 horas de cada día del val/test
        a.pred_todas = True
        assert not a.tta, "--tta no está implementado con --recurrente"
    global MASCARA_VARS, MASCARA_PX, VAPOR
    MASCARA_VARS = torch.tensor([float(v in a.vars.split(",")) for v in D.VARS])
    VAPOR = bool(getattr(a, "vapor", False))
    if a.zona:                                       # especialista por zona (vertiente del catálogo de píxeles)
        cp = D.catalogo_pixeles()
        MASCARA_PX = torch.from_numpy((cp.sort_values("pixel").vertiente.to_numpy() == a.zona)
                                      .reshape(70, 35).astype(np.float32))[None, None]
    feats = tuple(a.feats.split(","))
    sem = [int(s) for s in a.semillas.split(",")]
    print(f"dispositivo {DEV} | feats {feats} | ridge_in {a.ridge_in} | coords {a.coords} | {vars(a)}", flush=True)
    D.cargar()
    # el ridge (478 MB, fuera del repo) solo se abre si se usa: así corre en Kaggle sin ese archivo
    R = dict(np.load(a.ridge if os.path.isabs(a.ridge) else os.path.join(AQUI, a.ridge))) if a.sobre in ("ridge", "nucleo") or a.ridge_in else {}
    global RIDGE_EXTRA
    RIDGE_EXTRA = [dict(np.load(f if os.path.isabs(f) else os.path.join(AQUI, f))) for f in filter(None, a.ridge_extra.split(","))]
    lags = tuple(int(x) for x in a.lags.split(","))
    kw = dict(sobre=a.sobre, lead=a.lead, vida_media=a.vida_media, lags=lags, ctx=a.contexto,
              lags17=tuple(int(x) for x in a.lags17.split(",")) if a.lags17 else None,
              peso_regimen=a.peso_regimen, todas=a.pred_todas, peso_viento=a.peso_viento,
              pseudo=a.pseudo, pseudo_peso=a.pseudo_peso, dann_obj=a.dann_objetivo if a.dann else "")
    if a.dann or a.film_hora:                            # implementados solo en la U-Net y la rama de pérdida estándar
        assert not (a.plana or a.ncl or a.recurrente or a.cmixup or a.sam), \
            "--dann / --film-hora no se combinan con --plana, --ncl, --recurrente, --cmixup ni --sam"
        assert not (a.film_hora and a.fno), "--film-hora solo con la U-Net (DANN sí funciona con la FNO)"
    if a.resnet or a.convnext or a.swin or a.effnet or a.vit or a.vgg or a.sr:                           # it. 217/235: la ResNet o el ConvNeXt reemplazan a la U-Net propia
        assert not (a.fno or a.plana or a.ncl or a.recurrente or a.film_hora or a.atencion or a.glob), \
            "--resnet no se combina con --fno, --plana, --ncl, --recurrente, --film-hora, --atencion ni --glob"
    if a.film_hora:
        assert "hora" in feats, "--film-hora necesita el feature 'hora' en --feats"
    if a.dann:
        assert not (a.pseudo or a.ridge_in or a.lead or a.contexto or a.bolsas or a.tta or a.perdida_viento), \
            "--dann no se combina con --pseudo, --ridge-in, --lead, --contexto, --bolsas, --tta ni --perdida-viento"
    if a.pseudo:                                         # combinaciones no implementadas con pseudo-etiquetas
        assert not (a.bolsas or a.aux_t or a.peso_viento or a.recurrente or a.tta or a.pred_todas), \
            "--pseudo no se combina con --bolsas, --aux-t, --peso-viento, --recurrente, --tta ni --pred-todas"
    oof_all_idx, oof_all_P = [], []
    oof_idx, oof_P, oof_Ps, filas = [], [], {s: [] for s in sem}, []
    deltas = [float(x) for x in a.tta.split(",") if x]
    oof_tta = {dl: [] for dl in deltas}
    for fo in [x for x in a.folds.split(",") if x]:
        t0 = time.time()
        Dt = especializar(preparar(fo, R, feats, a.ridge_in, a.coords, a.glob or a.gfs17 > 0, **kw), a)
        if a.aux_t:
            Dt = agregar_aux_t(Dt)
        Ps, curvas, nets = [], [], []
        for s in sem:
            if a.recurrente:
                net, curva = entrenar_rec(Dt, a, s)
                Ps.append(predecir_rec(net, Dt))
            else:
                net, curva = entrenar(bolsa(Dt, s % (a.bolsas - a.bolsa_sin_ultimo), a.bolsas) if a.bolsas else Dt, a, s)
                Ps.append(predecir(net, Dt["Xv"].to(DEV), Dt["rv"], None if Dt["Gv"] is None else Dt["Gv"].to(DEV),
                                   Dt["sdr"]))
            oof_Ps[s].append(Ps[-1]); curvas.append(curva)
            if a.guardar_folds:
                torch.save(net.state_dict(), os.path.join(AQUI, "..", "models", f"{a.nombre}_{fo}_s{s}.pt"))
            if deltas:
                nets.append(net)
        P = np.mean(Ps, 0)                                   # ensamble de semillas (M9)
        ev = Dt["ev"]                                        # se puntúa solo en las horas evaluadas
        if deltas:                                           # libera el train antes de recalcular entradas
            Dt["Xa"] = Dt["Ra"] = Dt["Ga"] = None
        for dl in deltas:                                    # I3: TTA con el GFS desplazado
            Pt_ = predecir_tta(nets, fo, R, feats, a, kw, P, Dt["sdr"], dl)
            oof_tta[dl].append(Pt_[ev])
            print(f"{fo}: TTA δ={dl}: {D.score(P[ev], Dt['Yv'][ev])['score_oficial']:.4f} -> "
                  f"{D.score(Pt_[ev], Dt['Yv'][ev])['score_oficial']:.4f}", flush=True)
        del nets
        if a.pred_todas:                                     # 8.4: predicciones de todas las horas del val
            oof_all_idx.append(Dt["mv"]["idx"].to_numpy()); oof_all_P.append(P)
            for s_ in sem:
                oof_Ps[s_][-1] = oof_Ps[s_][-1][ev]
        s_r = D.score(D.recorte_fisico(a_rh(Dt["rv"][ev])), Dt["Yv"][ev])["score_oficial"]
        s_u = D.score(P[ev], Dt["Yv"][ev])
        s_sem = [round(D.score(p[ev], Dt["Yv"][ev])["score_oficial"], 4) for p in Ps]
        filas.append((fo, s_r, s_u))
        oof_idx.append(Dt["mv"]["idx"].to_numpy()[ev]); oof_P.append(P[ev])
        print(f"{fo}: base ({a.sobre}) {s_r:.4f} -> + U-Net {s_u['score_oficial']:.4f} | por semilla {s_sem} | RMSE "
              f"{[round(s_u[f'rmse_{v}'], 3) for v in D.VARS]} | curva {[(e, round(x, 4)) for e, x in curvas[0]]} "
              f"| {time.time() - t0:.0f}s", flush=True)
        del Dt; torch.cuda.empty_cache()
    out = {}
    if filas:
        sc = np.array([f[2]["score_oficial"] for f in filas])
        print(f"\nCV base {np.mean([f[1] for f in filas]):.4f} -> + U-Net {sc.mean():.4f} ± "
              f"{sc.std(ddof=1) if len(sc) > 1 else 0:.4f} | por fold {np.round(sc, 4).tolist()}", flush=True)
        out = {"oof_idx": np.concatenate(oof_idx), "oof_P": np.concatenate(oof_P),
               "folds": np.array([f[0] for f in filas]), "semillas": np.array(sem)}
        out.update({f"oof_P_s{s}": np.concatenate(v) for s, v in oof_Ps.items()})   # para comparar pareado (C6)
        out.update({f"oof_P_tta{dl:g}": np.concatenate(v) for dl, v in oof_tta.items()})
        if oof_all_idx:
            out.update(oof_all_idx=np.concatenate(oof_all_idx), oof_all_P=np.concatenate(oof_all_P))
    if a.final:
        Dt = especializar(preparar("final", R, feats, a.ridge_in, a.coords, a.glob or a.gfs17 > 0, **kw), a)
        if a.aux_t:
            Dt = agregar_aux_t(Dt)
        Ps, nets = [], []
        os.makedirs(os.path.join(AQUI, "..", "models"), exist_ok=True)
        for s in sem:
            if a.recurrente:
                net, _ = entrenar_rec(Dt, a, s, evaluar=False)
                Ps.append(predecir_rec(net, Dt))
            else:
                net, _ = entrenar(bolsa(Dt, s % (a.bolsas - a.bolsa_sin_ultimo), a.bolsas) if a.bolsas else Dt, a, s, evaluar=False)
                Ps.append(predecir(net, Dt["Xv"].to(DEV), Dt["rv"], None if Dt["Gv"] is None else Dt["Gv"].to(DEV),
                                   Dt["sdr"]))
            torch.save(net.state_dict(), os.path.join(AQUI, "..", "models", f"{a.nombre}_s{s}.pt"))
            if deltas:
                nets.append(net)
        Pt, ev = np.mean(Ps, 0), Dt["ev"]
        out.update(test_idx=Dt["mv"]["idx"].to_numpy()[ev], test_P=Pt[ev])
        if deltas:
            Dt["Xa"] = Dt["Ra"] = Dt["Ga"] = None
        for dl in deltas:                                    # I3: TTA también en el test
            out[f"test_P_tta{dl:g}"] = predecir_tta(nets, "final", R, feats, a, kw, Pt, Dt["sdr"], dl)[ev]
        if a.pred_todas:
            out.update(test_all_idx=Dt["mv"]["idx"].to_numpy(), test_all_P=Pt)
    sufijo = "" if filas else "_test"
    np.savez_compressed(os.path.join(AQUI, "oof", f"{a.nombre}{sufijo}.npz"), **out)
    print(f"Guardado oof/{a.nombre}{sufijo}.npz", flush=True)


if __name__ == "__main__":
    main()
