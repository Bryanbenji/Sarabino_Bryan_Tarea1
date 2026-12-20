"""Control HTTP de la imagen publicada. El valor esperado es independiente del despliegue."""
import http.client
import json
import math
import time
from urllib.request import urlopen

ESPERADO = 5
muestras = []
for _ in range(20):
    for ruta in ("/salud", "/pedidos/limite"):
        inicio = time.perf_counter_ns()
        codigo, cuerpo = 0, b""
        try:
            with urlopen("http://127.0.0.1:8080" + ruta, timeout=3) as respuesta:
                codigo = respuesta.status
                cuerpo = respuesta.read()
        except (OSError, http.client.HTTPException) as exc:
            codigo = getattr(exc, "code", 0)
        ms = (time.perf_counter_ns() - inicio) / 1_000_000
        try:
            datos = json.loads(cuerpo)
        except (ValueError, UnicodeError):
            datos = {}
        if not isinstance(datos, dict):
            datos = {}
        limite = datos.get("limite")
        correcto = (codigo == 200 and datos.get("estado") == "activo"
                    and datos.get("version") == "2.0"
                    and (ruta == "/salud" or limite == ESPERADO))
        muestras.append(dict(ruta=ruta, http=codigo, limite=limite,
                             ms=ms, error=not correcto))

n = len(muestras)
errores = sum(m["error"] for m in muestras)
tasa = 100 * errores / n
p90 = sorted(m["ms"] for m in muestras)[math.ceil(0.9 * n) - 1]
salud = sum(m["ruta"] == "/salud" and m["http"] == 200 for m in muestras)
pedidos = [m for m in muestras if m["ruta"] == "/pedidos/limite"]
aciertos = sum(not m["error"] for m in pedidos)
aprobado = salud == 20 and aciertos == 20 and tasa <= 1 and p90 <= 500
resumen = dict(solicitudes=n, salud_200=salud, pedidos_200=sum(m["http"] == 200 for m in pedidos),
               limites=sorted({str(m["limite"]) for m in pedidos}), aciertos=aciertos,
               errores=errores, tasa=tasa, p90_ms=round(p90, 4), aprobado=aprobado)
for m in muestras:
    print(json.dumps(m))
print("RESULTADO", json.dumps(resumen))
with open("mediciones.json", "w") as archivo:
    json.dump(dict(resumen=resumen, muestras=muestras), archivo, indent=2)
if not aprobado:
    raise SystemExit("Entrega bloqueada por incumplimiento del control operativo")
