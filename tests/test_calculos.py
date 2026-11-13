# ============================================================
# 📁 RUTA : tests/test_calculos.py
# 📌 ARCHIVO: test_calculos.py
# 📝 RESUMEN: Pruebas de las reglas de cálculo (RF05, RF06) con el
#             ejemplo del Documento Visión: tarifa de 3.00 USD con 10 m³
#             incluidos y 0.25 USD por m³ adicional.
# CÓMO SE EJECUTA:  pytest
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# Estas pruebas garantizan que nadie "rompa" la fórmula de cobro sin
# darse cuenta: si alguien cambia calculos.py y el resultado del ejemplo
# del Documento Visión deja de ser 5.00 USD, pytest lo marca en rojo.
#
# pytest.raises(ValueError) verifica que el código SÍ lance un error
# cuando recibe datos imposibles (por ejemplo, consumo negativo).
# ============================================================

from decimal import Decimal

import pytest

from src.utils.calculos import calcular_consumo, calcular_planilla, calcular_valor_planilla

# Tarifa de prueba del Documento Visión.
TARIFA = {"valor_base": 3.00, "m3_incluidos": 10, "valor_m3_adicional": 0.25}


def test_consumo_es_actual_menos_anterior():
    assert calcular_consumo(120, 138) == Decimal("18.00")


def test_consumo_con_decimales():
    # Con float esto daría 0.19999…; con Decimal da exactamente 0.20.
    assert calcular_consumo("100.10", "100.30") == Decimal("0.20")


def test_consumo_negativo_lanza_error():
    with pytest.raises(ValueError):
        calcular_consumo(138, 120)


def test_ejemplo_del_documento_vision():
    """18 m³ → 3.00 + 8 × 0.25 = 5.00 USD."""
    # **TARIFA pasa el diccionario como argumentos con nombre.
    assert calcular_valor_planilla(18, **TARIFA) == Decimal("5.00")


@pytest.mark.parametrize("consumo, esperado", [
    (0, "3.00"),      # sin consumo paga solo la base
    (10, "3.00"),     # justo los m³ incluidos
    (11, "3.25"),
    (25.5, "6.88"),   # 3.00 + 15.5 × 0.25 = 6.875 → 6.88
])
def test_valor_planilla(consumo, esperado):
    assert calcular_valor_planilla(consumo, **TARIFA) == Decimal(esperado)


def test_calcular_planilla_completa():
    # La función completa devuelve los tres valores que ve el lector en pantalla.
    r = calcular_planilla(120, 138, TARIFA)
    assert r == {"consumo_m3": Decimal("18.00"), "excedente_m3": Decimal("8.00"),
                 "valor_total": Decimal("5.00")}


def test_consumo_negativo_en_valor_lanza_error():
    with pytest.raises(ValueError):
        calcular_valor_planilla(-1, **TARIFA)
