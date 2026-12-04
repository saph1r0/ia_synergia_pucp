"""Selección reproducible de ubicaciones oficiales; no conserva datos de personal."""
import argparse
import hashlib
import json
import struct
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://escale.minedu.gob.pe/documents/10156/958881/Padron_web_20261125.zip"
PROVINCIAS = ("HUARAZ", "RECUAY", "CARHUAZ")


def registros(stream):
    header = stream.read(32)
    count, header_size, record_size = struct.unpack_from("<IHH", header, 4)
    # El archivo oficial usa marca 0x02 (OEM 850); validar en lugar de perder tildes.
    if header[29] != 2:
        raise ValueError("Codificación DBF no reconocida: revisar antes de importar")
    fields, offset = {}, 1
    while True:
        first = stream.read(1)
        if first == b"\r":
            break
        if not first:
            raise ValueError("Cabecera DBF incompleta")
        block = first + stream.read(31)
        name = block[:11].split(b"\0")[0].decode("ascii")
        fields[name] = slice(offset, offset + block[16])
        offset += block[16]
    stream.read(header_size - (32 + 32 * len(fields) + 1))
    # Lista permitida: no extraer director, teléfono, correo ni otros datos personales.
    wanted = ("COD_MOD", "ANEXO", "CODLOCAL", "CEN_EDU", "D_NIV_MOD", "D_GESTION",
              "D_PROV", "D_DIST", "D_DREUGEL", "DAREACENSO", "D_ESTADO", "NLAT_IE", "NLONG_IE")
    for _ in range(count):
        record = stream.read(record_size)
        if len(record) != record_size:
            raise ValueError("Registro DBF incompleto")
        if record[:1] == b"*":
            continue
        yield {key: record[fields[key]].decode("cp850").strip() for key in wanted}


def importar(zip_path, static_path, por_provincia=10):
    if por_provincia < 1:
        raise ValueError("El tamaño de selección debe ser positivo")
    with np.load(static_path, allow_pickle=False) as static:
        lats, lons, dem = static["wrf_lats"], static["wrf_lons"], static["dem"]
    candidates = []
    with zipfile.ZipFile(zip_path) as archive, archive.open("Padron_web.dbf") as stream:
        for row in registros(stream):
            if (row["D_PROV"] not in PROVINCIAS or row["D_ESTADO"] != "Activo"
                    or row["DAREACENSO"] != "Rural" or not row["D_GESTION"].startswith("Pública")
                    or row["D_NIV_MOD"] not in ("Primaria", "Secundaria")):
                continue
            try:
                lat, lon = float(row["NLAT_IE"]), float(row["NLONG_IE"])
            except ValueError:
                continue
            if not (lats.min() <= lat <= lats.max() and lons.min() <= lon <= lons.max()):
                continue
            i, j = int(abs(lats - lat).argmin()), int(abs(lons - lon).argmin())
            cell_height = float(dem[i, j])
            if cell_height < 3500:
                continue
            candidates.append({
                "id": row["COD_MOD"] + "-" + row["ANEXO"], "codigo_modular": row["COD_MOD"],
                "anexo": row["ANEXO"], "codigo_local": row["CODLOCAL"], "nombre": row["CEN_EDU"],
                "nivel": row["D_NIV_MOD"], "provincia": row["D_PROV"], "distrito": row["D_DIST"],
                "ugel": row["D_DREUGEL"], "lat": lat, "lon": lon,
                "altura_m": None, "altura_celda_m": round(cell_height, 1),
                "ubicacion": "padron_oficial_sin_verificacion_en_campo",
            })
    selected = []
    seen = set()
    for province in PROVINCIAS:
        rows = sorted((s for s in candidates if s["provincia"] == province),
                      key=lambda s: (abs(s["altura_celda_m"] - 3800), s["id"]))
        added = 0
        for school in rows:
            key = school["codigo_local"] or (school["lat"], school["lon"])
            if key in seen:
                continue
            seen.add(key)
            selected.append(school)
            added += 1
            if added >= por_provincia:
                break
    return {
        "version": 1, "fuente": SOURCE, "fecha_padron": "2026-11-25",
        "sha256_archivo_fuente": hashlib.sha256(Path(zip_path).read_bytes()).hexdigest(),
        "criterio": "Servicios activos, públicos, rurales, primaria/secundaria, en el dominio; "
                    "celda DEM >=3500 m. Hasta 10 locales distintos por provincia, cercanos a celda de 3800 m.",
        "advertencia": "Las coordenadas provienen del padrón; falta verificación local. La altura de la celda "
                       "no es la altura del local. No se aplica corrección de altura a estas escuelas.",
        "escuelas": selected,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, required=True)
    parser.add_argument("--static", type=Path, default=ROOT / "data/static.npz")
    parser.add_argument("--salida", type=Path, default=ROOT / "app/catalogo_escuelas.json")
    args = parser.parse_args()
    catalog = importar(args.zip, args.static)
    args.salida.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(catalog['escuelas'])} escuelas guardadas en {args.salida}")


if __name__ == "__main__":
    main()
