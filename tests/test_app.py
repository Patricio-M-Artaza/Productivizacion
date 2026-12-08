
from app import app

# Creamos un cliente de pruebas para simular peticiones HTTP
def crear_cliente():
    app.config["TESTING"] = True
    return app.test_client()


# 1. Comprobamos que el endpoint /health funciona
def test_health():
    cliente = crear_cliente()

    respuesta = cliente.get("/health")

    assert respuesta.status_code == 200

    datos = respuesta.get_json()

    assert "modelo" in datos
    assert "variables" in datos


# 2. Comprobamos la predicción utilizando parámetros PATH
def test_predict_path():
    cliente = crear_cliente()

    respuesta = cliente.get("/predict/Seagate/120/40")

    assert respuesta.status_code == 200

    datos = respuesta.get_json()

    assert "riesgo" in datos
    assert "decision" in datos
    assert 0 <= datos["riesgo"] <= 1


# 3. Comprobamos la predicción utilizando parámetros QUERY
def test_predict_query():
    cliente = crear_cliente()

    respuesta = cliente.get("/predict?fabricante=Seagate&reasignados=120&pendientes=40")

    assert respuesta.status_code == 200

    datos = respuesta.get_json()

    assert "riesgo" in datos
    assert "decision" in datos
    assert 0 <= datos["riesgo"] <= 1


# 4. Comprobamos la predicción enviando datos mediante JSON (POST)
def test_predict_json():
    cliente = crear_cliente()

    respuesta = cliente.post(
        "/predict",
        json={"fabricante": "Seagate", "smart_5_raw": 120, "smart_197_raw": 40}
    )

    assert respuesta.status_code == 200

    datos = respuesta.get_json()

    assert "riesgo" in datos
    assert "decision" in datos
    assert 0 <= datos["riesgo"] <= 1


# 5. Comprobamos que un fabricante incorrecto devuelve un error 400
def test_fabricante_incorrecto():
    cliente = crear_cliente()

    respuesta = cliente.get("/predict/Apple/120/40")

    assert respuesta.status_code == 400
    assert "error" in respuesta.get_json()


# 6. Comprobamos que una variable desconocida devuelve un error 400
def test_variable_desconocida():
    cliente = crear_cliente()

    respuesta = cliente.post("/predict", json={"color": "rojo"})

    assert respuesta.status_code == 400
    assert "error" in respuesta.get_json()


def test_predict_sin_json():
    cliente = crear_cliente()

    respuesta = cliente.post("/predict", data="hola")

    assert respuesta.status_code == 400
    assert "error" in respuesta.get_json()


def test_predict_json_mal_formado():
    cliente = crear_cliente()

    respuesta = cliente.post("/predict", data="esto no es un json", content_type="application/json")

    assert respuesta.status_code == 400
    assert "error" in respuesta.get_json()

# ---------------------------------------------------------------------------
# Pruebas añadidas en feature/despliegue-docs
# ---------------------------------------------------------------------------
import importlib
import json


# La página de inicio responde y explica las rutas (es lo primero que se abre en Render)
def test_inicio_lista_las_rutas():
    respuesta = crear_cliente().get("/")
    assert respuesta.status_code == 200
    assert "POST /predict" in respuesta.get_json()["rutas"]


def test_health_indica_status_ok():
    assert crear_cliente().get("/health").get_json()["status"] == "ok"


# La query acepta cualquier variable del modelo, no solo los alias
def test_query_con_nombres_del_modelo_no_se_ignoran():
    cliente = crear_cliente()
    con_alias = cliente.get("/predict?fabricante=Seagate&reasignados=192&pendientes=10616").get_json()
    con_nombres = cliente.get("/predict?fabricante=Seagate&smart_5_raw=192&smart_197_raw=10616").get_json()
    assert con_nombres["datos_usados"]["smart_5_raw"] == 192
    assert con_nombres["datos_usados"]["smart_197_raw"] == 10616
    assert con_nombres["riesgo"] == con_alias["riesgo"]


def test_query_con_parametro_desconocido_da_400():
    respuesta = crear_cliente().get("/predict?color=rojo")
    assert respuesta.status_code == 400
    assert "error" in respuesta.get_json()


def test_query_con_alias_y_nombre_a_la_vez_da_400():
    respuesta = crear_cliente().get("/predict?reasignados=1&smart_5_raw=2")
    assert respuesta.status_code == 400


# El POST acepta varios discos a la vez, como en model/ejemplos/varios_discos.json
def test_predict_json_varios_discos():
    with open("model/ejemplos/varios_discos.json", encoding="utf-8") as f:
        cuerpo = json.load(f)
    respuesta = crear_cliente().post("/predict", json=cuerpo)
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["n_discos"] == len(cuerpo["discos"])
    assert all(0 <= r["riesgo"] <= 1 for r in datos["resultados"])


def test_predict_json_varios_discos_con_error_dice_cual():
    respuesta = crear_cliente().post("/predict", json={"discos": [{"smart_5_raw": 1}, {"fabricante": "Apple"}]})
    assert respuesta.status_code == 400
    assert respuesta.get_json()["error"].startswith("Disco 1")


# Los errores de Flask también se devuelven en JSON
def test_ruta_inexistente_da_404_en_json():
    respuesta = crear_cliente().get("/no-existe")
    assert respuesta.status_code == 404
    assert respuesta.is_json
    assert respuesta.get_json()["codigo"] == 404


def test_numero_no_entero_en_el_path_da_404_en_json():
    respuesta = crear_cliente().get("/predict/Seagate/abc/40")
    assert respuesta.status_code == 404
    assert respuesta.is_json


def test_metodo_no_permitido_da_405_en_json():
    respuesta = crear_cliente().delete("/predict")
    assert respuesta.status_code == 405
    assert respuesta.is_json
    assert "GET" in respuesta.headers["Allow"]


def test_error_inesperado_da_500_en_json(monkeypatch):
    modulo_app = importlib.import_module("app")

    def falla(datos):
        raise RuntimeError("fallo simulado")

    monkeypatch.setattr(modulo_app, "predecir", falla)
    respuesta = crear_cliente().get("/predict?reasignados=1")
    assert respuesta.status_code == 500
    assert respuesta.get_json() == {"error": "Error interno del servidor", "codigo": 500}
