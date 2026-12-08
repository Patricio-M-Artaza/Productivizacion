"""
probar_api.py
Prueba todas las rutas de la API (en local o en Render) y muestra un resumen.

Uso (desde la raíz del proyecto):
    python scripts/probar_api.py                                    # API local en http://127.0.0.1:5000
    python scripts/probar_api.py https://uptime-guard-api.onrender.com

Solo usa la librería estándar de Python: no hace falta instalar nada más.
Truco para la presentación: ejecutadlo 2-3 minutos antes de empezar para "despertar" el servicio de Render
(el plan gratuito se duerme tras 15 minutos sin peticiones y tarda alrededor de un minuto en arrancar).
"""
import json
import sys
import time
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000").rstrip("/")

# (método, ruta, cuerpo JSON o None, código HTTP esperado)
PRUEBAS = [
    ("GET", "/", None, 200),
    ("GET", "/health", None, 200),
    ("GET", "/predict/Seagate/192/10616", None, 200),
    ("GET", "/predict?fabricante=Seagate&reasignados=192&pendientes=10616", None, 200),
    ("GET", "/predict?fabricante=WDC&smart_197_raw=40&datacenter=phx1", None, 200),
    ("POST", "/predict", {"fabricante": "Seagate", "smart_5_raw": 192, "smart_197_raw": 10616, "delta7_197": 6736}, 200),
    ("POST", "/predict", {"discos": [{"smart_197_raw": 0}, {"smart_5_raw": 192, "smart_197_raw": 10616}]}, 200),
    ("GET", "/predict/Apple/120/40", None, 400),
    ("POST", "/predict", {"color": "rojo"}, 400),
    ("GET", "/no-existe", None, 404),
]


def peticion(metodo, ruta, cuerpo):
    """Hace la petición y devuelve (código HTTP, JSON de la respuesta)."""
    datos = None
    cabeceras = {}
    if cuerpo is not None:
        datos = json.dumps(cuerpo).encode("utf-8")
        cabeceras["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + ruta, data=datos, headers=cabeceras, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=120) as respuesta:  # 120 s: margen para el arranque en frío de Render
            return respuesta.status, json.loads(respuesta.read())
    except urllib.error.HTTPError as error:  # 4xx y 5xx también traen JSON
        return error.code, json.loads(error.read())


def resumen(json_respuesta):
    """Una línea con lo importante de la respuesta."""
    if "riesgo" in json_respuesta:
        return "riesgo " + str(json_respuesta["riesgo"]) + " -> " + json_respuesta["decision"]
    if "resultados" in json_respuesta:
        return ", ".join(str(r["riesgo"]) + " " + r["decision"] for r in json_respuesta["resultados"])
    if "error" in json_respuesta:
        return "error: " + str(json_respuesta["error"])[:90]
    if "status" in json_respuesta:
        return "status: " + json_respuesta["status"]
    return json_respuesta.get("api", "")


def main():
    print("Probando " + BASE + "\n")
    fallos = 0
    for metodo, ruta, cuerpo, esperado in PRUEBAS:
        inicio = time.time()
        try:
            codigo, json_respuesta = peticion(metodo, ruta, cuerpo)
        except Exception as error:  # sin conexión, timeout, respuesta que no es JSON...
            codigo, json_respuesta = None, {"error": repr(error)}
        segundos = time.time() - inicio
        correcto = codigo == esperado
        fallos += not correcto
        print(("OK   " if correcto else "FALLO") + f" {metodo:4} {ruta[:62]:62} {str(codigo):>4} {segundos:5.2f}s  "
              + resumen(json_respuesta))
    print("\n" + ("Todo correcto" if fallos == 0 else str(fallos) + " prueba(s) con fallo"))
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
