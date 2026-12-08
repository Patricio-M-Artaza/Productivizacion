"""
predecir.py
Carga el modelo de Uptime Guard y calcula el riesgo de que un disco duro falle en los próximos 30 días.

El modelo (Random Forest dentro de un Pipeline de scikit-learn) se entrenó con datos públicos de Backblaze.
Necesita 17 variables. Si en la petición falta alguna, se rellena con su valor típico (la mediana del train),
así la API puede predecir aunque solo le lleguen 2 o 3 datos.

Uso desde la API (Flask):
    from model.predecir import predecir, predecir_varios
    predecir({"fabricante": "Seagate", "smart_5_raw": 120, "smart_197_raw": 40})
"""
import json
import pickle
from pathlib import Path
import pandas as pd
import math

CARPETA = Path(__file__).parent

# 1. Se carga todo UNA sola vez, al importar el módulo (al arrancar la app)
with open(CARPETA / "final_model.pkl", "rb") as archivo:
    MODELO = pickle.load(archivo)
with open(CARPETA / "config_modelo.json", encoding = "utf-8") as archivo:
    CONFIG = json.load(archivo)
with open(CARPETA / "valores_tipicos.json", encoding = "utf-8") as archivo:
    TIPICOS = json.load(archivo)

VARIABLES_NUM = CONFIG["features_num"]
VARIABLES_CAT = CONFIG["features_cat"]
COLUMNAS = VARIABLES_NUM + VARIABLES_CAT
UMBRAL_VIGILAR = CONFIG["umbral_vigilar"]
UMBRAL_SUSTITUIR = CONFIG["umbral_sustituir"]
# Comprobamos que los umbrales estén dentro del rango correcto y ordenados
if not (0 <= UMBRAL_VIGILAR < UMBRAL_SUSTITUIR <= 1):
    raise ValueError("Los umbrales del modelo no son válidos")
VALORES_CAT = {"fabricante": TIPICOS["fabricantes"], "datacenter": TIPICOS["datacenters"]}
POR_DEFECTO_CAT = {"fabricante": "Seagate", "datacenter": "sac2"}


def semaforo(riesgo):
    """Traduce la puntuación de riesgo (0 a 1) a una decisión para el equipo de operaciones."""
    if riesgo >= UMBRAL_SUSTITUIR:
        return "Sustituir"
    if riesgo >= UMBRAL_VIGILAR:
        return "Vigilar"
    return "OK"


def completar(datos):
    """
    Comprueba los datos recibidos y rellena los que faltan con valores típicos.
    Lanza ValueError con un mensaje claro si algo no es válido (la API lo devuelve como error 400).
    """
    if not isinstance(datos, dict):
        raise ValueError("Los datos de un disco deben ser un objeto JSON, por ejemplo {\"smart_5_raw\": 10}")

    desconocidas = [clave for clave in datos if clave not in COLUMNAS]
    if len(desconocidas) > 0:
        raise ValueError("Variables desconocidas: " + ", ".join(desconocidas) + ". Las válidas son: " + ", ".join(COLUMNAS))

    disco = dict(TIPICOS["medianas"])
    disco.update(POR_DEFECTO_CAT)

    for clave, valor in datos.items():
        if clave in VARIABLES_CAT:
            if valor not in VALORES_CAT[clave]:
                raise ValueError("Valor no válido para " + clave + ": " + str(valor)
                                 + ". Valores posibles: " + ", ".join(VALORES_CAT[clave]))
            disco[clave] = valor
        else:
            try:
                numero = float(valor)
            except (TypeError, ValueError):
                raise ValueError("La variable " + clave + " debe ser un número y ha llegado: " + str(valor))

            # Comprobamos que el número sea finito (evitamos NaN e infinitos)
            if not math.isfinite(numero):
                raise ValueError("La variable " + clave + " debe ser un número finito")

            # Comprobamos que el número no sea negativo
            if numero < 0:
                raise ValueError("La variable " + clave + " no puede ser negativa")

            disco[clave] = numero

            # try:
            #     numero = float(valor)
            # except (TypeError, ValueError):
            #     raise ValueError("La variable " + clave + " debe ser un número y ha llegado: " + str(valor))
            # if numero < 0:
            #     raise ValueError("La variable " + clave + " no puede ser negativa")
            # disco[clave] = numero

    if disco["disco_nuevo"] not in [0, 1]:
        raise ValueError("disco_nuevo solo puede valer 0 o 1")
    comprobar_coherencia(disco, enviadas = list(datos))
    return disco


# Cada tendencia y la lectura de hoy de la que sale (tendencia = lectura de hoy - lectura de hace 30 o 7 días)
TENDENCIAS = {"delta_1": "smart_1_raw", "delta_5": "smart_5_raw", "delta_12": "smart_12_raw",
              "delta_197": "smart_197_raw", "delta7_5": "smart_5_raw", "delta7_197": "smart_197_raw"}


def comprobar_coherencia(disco, enviadas):
    """
    Comprueba que las variables tienen sentido entre sí (igual que la validación de la app de Uptime Guard).
    Así la API no predice discos imposibles, por ejemplo 900 sectores nuevos en 7 días con 0 sectores hoy.
    Si el dato que no cuadra no lo ha enviado el usuario (se rellenó con el valor típico), se sube al mínimo
    coherente en lugar de dar error. Si los dos datos los ha enviado el usuario, es un error 400.
    """
    # 1. Rellenar de forma coherente lo que no se ha enviado
    if disco["disco_nuevo"] == 0 and "delta_5" not in enviadas and disco["delta7_5"] > disco["delta_5"]:
        disco["delta_5"] = disco["delta7_5"]
    for tendencia, lectura in TENDENCIAS.items():
        if lectura not in enviadas and disco[tendencia] > disco[lectura]:
            disco[lectura] = disco[tendencia]

    # 2. Comprobar
    for tendencia, lectura in TENDENCIAS.items():
        # lo que ha subido un contador no puede ser mayor que su valor de hoy
        if disco[tendencia] > disco[lectura]:
            raise ValueError("Datos incoherentes: " + tendencia + " (" + str(disco[tendencia]) + ") no puede ser mayor que "
                             + lectura + " (" + str(disco[lectura]) + "), porque es lo que ha subido ese contador")
    if disco["disco_nuevo"] == 1:
        # sin lectura de hace 30 días, las tendencias de 30 días valen 0 (así se calcularon en el entrenamiento)
        for tendencia in ["delta_1", "delta_5", "delta_12", "delta_197"]:
            if disco[tendencia] > 0:
                raise ValueError("Datos incoherentes: un disco nuevo (disco_nuevo = 1) no tiene lectura de hace 30 días, "
                                 + "así que " + tendencia + " debe valer 0")
    elif disco["delta7_5"] > disco["delta_5"]:
        # los sectores reasignados nunca bajan: lo que suben en 7 días no puede ser más que lo que suben en 30
        raise ValueError("Datos incoherentes: delta7_5 (" + str(disco["delta7_5"]) + ") no puede ser mayor que delta_5 ("
                         + str(disco["delta_5"]) + "), porque los sectores reasignados nunca bajan")


def predecir(datos):
    """Predice un disco. Devuelve la puntuación de riesgo, la decisión del semáforo y los datos usados."""
    disco = completar(datos)
    fila = pd.DataFrame([disco])[COLUMNAS]
    riesgo = float(MODELO.predict_proba(fila)[0, 1])
    return {"riesgo": round(riesgo, 3),
            "decision": semaforo(riesgo),
            "datos_usados": disco}


def predecir_varios(lista):
    """Predice varios discos a la vez (lista de diccionarios). Más rápido que llamar a predecir() en bucle."""
    if not isinstance(lista, list) or len(lista) == 0:
        raise ValueError("Envía una lista con al menos un disco")
    if len(lista) > 1000:
        raise ValueError("Como máximo 1.000 discos por petición")
    discos = []
    for posicion, datos in enumerate(lista):
        try:
            discos.append(completar(datos))
        except ValueError as error:  # decimos qué disco de la lista falla (empezando a contar en 0)
            raise ValueError("Disco " + str(posicion) + ": " + str(error))
    riesgos = MODELO.predict_proba(pd.DataFrame(discos)[COLUMNAS])[:, 1]
    resultado = []
    for disco, riesgo in zip(discos, riesgos):
        resultado.append({"riesgo": round(float(riesgo), 3), "decision": semaforo(float(riesgo)), "datos_usados": disco})
    return resultado


def info_modelo():
    """Datos del modelo para mostrarlos en la API (por ejemplo en /health o en la página de inicio)."""
    return {"modelo": "Uptime Guard · Random Forest (scikit-learn)",
            "predice": "riesgo de que un disco duro falle en los próximos 30 días",
            "variables": COLUMNAS,
            "umbral_vigilar": UMBRAL_VIGILAR,
            "umbral_sustituir": UMBRAL_SUSTITUIR,
            "fabricantes": VALORES_CAT["fabricante"],
            "datacenters": VALORES_CAT["datacenter"]}


if __name__ == "__main__":
    # Prueba rápida:  python model/predecir.py
    print(predecir({}))
    print(predecir({"fabricante": "Seagate", "smart_5_raw": 192, "smart_197_raw": 10616, "delta7_197": 6736}))