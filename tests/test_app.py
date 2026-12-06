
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