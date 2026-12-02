"""Pruebas del módulo del modelo. Ejecutar desde la raíz del proyecto:  pytest"""
import json

import pytest

from model.predecir import COLUMNAS, predecir, predecir_varios


def test_disco_sin_datos_usa_valores_tipicos():
    resultado = predecir({})
    assert 0 <= resultado["riesgo"] <= 1
    assert resultado["decision"] == "OK"
    assert set(resultado["datos_usados"]) == set(COLUMNAS)


def test_disco_con_sectores_danados_da_sustituir():
    with open("model/ejemplos/disco_riesgo.json", encoding = "utf-8") as f:
        assert predecir(json.load(f))["decision"] == "Sustituir"


def test_varios_discos():
    with open("model/ejemplos/varios_discos.json", encoding = "utf-8") as f:
        discos = json.load(f)["discos"]
    assert len(predecir_varios(discos)) == len(discos)


@pytest.mark.parametrize("datos", [{"color": "rojo"}, {"smart_5_raw": "mucho"}, {"smart_5_raw": -1},
                                   {"fabricante": "Apple"}, {"disco_nuevo": 3}, "no es un diccionario"])
def test_datos_no_validos_dan_error_claro(datos):
    with pytest.raises(ValueError):
        predecir(datos)


def test_lista_vacia_da_error():
    with pytest.raises(ValueError):
        predecir_varios([])
