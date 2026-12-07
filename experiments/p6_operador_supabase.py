"""Prueba de extremo a extremo del operador contra Supabase LOCAL (no el remoto).
Crea un operador de prueba en Auth local, inicia sesión por la API y aprueba un aviso.
Requiere: SUPABASE_URL y SUPABASE_SERVICE_KEY del stack local (npx supabase status -o env)."""
import os, secrets, sys, time, subprocess
import httpx
from pathlib import Path
URL, SK, AK = os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"], os.environ["ANON_KEY"]
correo = f"operador-prueba-{int(time.time())}@local.test"
clave = secrets.token_urlsafe(16)
admin = {"apikey": SK, "Authorization": f"Bearer {SK}"}
r = httpx.post(f"{URL}/auth/v1/admin/users", headers=admin, json={"email": correo, "password": clave, "email_confirm": True})
print("crear operador de prueba:", r.status_code)
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.api:app", "--port", "8011"],
                       cwd=Path(__file__).resolve().parent.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    B = "http://127.0.0.1:8011"
    for _ in range(40):
        try: httpx.get(f"{B}/api/salud", timeout=2); break
        except Exception: time.sleep(1)
    cuerpo = {"fecha": "2024-07-15", "distritos": ["Marcará"], "texto": "Señal elevada en la lectura de 16 h. Evita el uso de fuego."}
    print("1) aprobar sin token:", httpx.post(f"{B}/api/avisos", json=cuerpo).status_code, "(esperado 401)")
    t = httpx.post(f"{B}/api/sesion", json={"correo": correo, "contrasena": "clave-incorrecta"}).status_code
    print("2) sesión con clave incorrecta:", t, "(esperado 401)")
    tok = httpx.post(f"{B}/api/sesion", json={"correo": correo, "contrasena": clave}).json()["access_token"]
    r = httpx.post(f"{B}/api/avisos", json=cuerpo, headers={"Authorization": f"Bearer {tok}"})
    print("3) aprobar con token de operador:", r.status_code, r.json().get("almacen"), "(esperado 201, supabase)")
    h = httpx.get(f"{B}/api/historial").json()
    print("4) historial vía API:", len(h), "filas · primera:", h[0]["estado"] if h else None)
finally:
    srv.terminate()
anon = {"apikey": AK, "Authorization": f"Bearer {AK}"}
r = httpx.get(f"{URL}/rest/v1/avisos?select=id", headers=anon)
print("5) lectura anónima de avisos (RLS):", r.status_code, "filas:", len(r.json()) if r.status_code == 200 else r.text[:80])
w = httpx.post(f"{URL}/rest/v1/avisos", headers={**anon, "Content-Type": "application/json"},
               json={"fecha_lima": "2024-07-15", "distritos": ["Marcará"], "texto": "prueba anónima de escritura"})
print("6) escritura anónima (RLS):", w.status_code, "(esperado 401 o 403)")
