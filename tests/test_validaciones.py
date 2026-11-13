# ============================================================
# 📁 RUTA : tests/test_validaciones.py
# 📌 ARCHIVO: test_validaciones.py
# 📝 RESUMEN: Pruebas automáticas de las validaciones (RF03, RF05, RNF05):
#             cédula ecuatoriana, nombres, teléfono, período y lecturas.
# CÓMO SE EJECUTA:  pytest
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿QUÉ ES UNA PRUEBA AUTOMÁTICA?
# Es código que revisa que otro código funcione. pytest busca las funciones
# que empiezan con "test_" y las ejecuta; "assert" verifica que algo sea
# cierto. Si un assert falla, pytest marca la prueba en rojo y dice dónde.
#
# @pytest.mark.parametrize repite la misma prueba con varios datos
# distintos, así una sola función prueba muchos casos.
#
# Estas pruebas no necesitan internet ni Supabase: son las que el RNF05
# del Documento Visión pide ("Prueba automática con pytest").
# ============================================================

from datetime import date

import pytest

from src.utils.validaciones import (convertir_numero, validar_cedula, validar_correo,
                                    validar_lectura, validar_nombre, validar_periodo,
                                    validar_telefono)


# ---------------------------- Cédula (HU02) ----------------------------
# Cédulas ficticias con dígito verificador correcto (las mismas de 03_datos_prueba.sql).
@pytest.mark.parametrize("cedula", ["1710034065", "0926687856", "1104680135", "1301234561"])
def test_cedulas_validas(cedula):
    assert validar_cedula(cedula) == (True, "")


# Cada caso inválido debe rechazarse Y explicar el motivo correcto.
@pytest.mark.parametrize("cedula, motivo", [
    ("", "10 dígitos"),             # vacía
    ("17100340", "10 dígitos"),     # muy corta
    ("17100340AB", "10 dígitos"),   # con letras
    ("2510034065", "provincia"),    # provincia 25 no existe
    ("1790034065", "tercer dígito"),# tercer dígito 9 (no es persona natural)
    ("1710034066", "verificador"),  # último dígito alterado
])
def test_cedulas_invalidas_indican_motivo(cedula, motivo):
    ok, mensaje = validar_cedula(cedula)
    assert not ok
    assert motivo in mensaje


def test_cedula_con_espacios_se_limpia():
    # Los espacios accidentales no deben hacer fallar una cédula correcta.
    assert validar_cedula("  1710034065 ")[0]


# --------------------------- Nombres y teléfono ---------------------------
def test_nombre_con_tildes_y_enie():
    assert validar_nombre("José Ñúñez", "El nombre")[0]


def test_nombre_vacio_o_con_numeros():
    assert not validar_nombre("", "El nombre")[0]
    assert not validar_nombre("Juan123", "El nombre")[0]


@pytest.mark.parametrize("telefono, esperado", [
    ("", True),              # opcional
    ("0991234567", True),    # celular
    ("042345678", True),     # convencional de Guayas
    ("12345", False),        # muy corto
    ("0891234567", False),   # celular que no empieza con 09
])
def test_telefono(telefono, esperado):
    assert validar_telefono(telefono)[0] is esperado


def test_correo():
    assert validar_correo("tesorero@junta.ec")[0]
    assert not validar_correo("tesorero.junta.ec")[0]   # falta la @


# ------------------------------ Período ------------------------------
def test_periodo_actual_es_valido():
    # Se arma el mes actual en el momento de correr la prueba.
    hoy = date.today()
    assert validar_periodo(f"{hoy.year}-{hoy.month:02d}")[0]


# Mes 13, mes sin cero, año de 2 dígitos, texto, año futuro y año muy antiguo.
@pytest.mark.parametrize("periodo", ["2026-13", "2026-1", "26-01", "enero", "2999-01", "1999-12"])
def test_periodo_invalido(periodo):
    assert not validar_periodo(periodo)[0]


# ------------------------- Lecturas (HU04, RNF05) -------------------------
def test_lectura_mayor_o_igual_es_valida():
    assert validar_lectura(120, 138)[0]
    assert validar_lectura(120, 120)[0]   # consumo 0 también es válido


def test_lectura_menor_a_la_anterior_se_rechaza():
    # HU04 criterio 2: el medidor no puede retroceder.
    ok, mensaje = validar_lectura(138, 120)
    assert not ok
    assert "no puede ser menor" in mensaje


# Acepta coma o punto decimal y redondea a 2 decimales.
@pytest.mark.parametrize("texto, esperado", [("18", 18.0), ("18,5", 18.5), (" 3.256 ", 3.26)])
def test_convertir_numero(texto, esperado):
    assert convertir_numero(texto, "Valor")[0] == esperado


@pytest.mark.parametrize("texto", ["", "abc", "-4"])
def test_convertir_numero_invalido(texto):
    valor, mensaje = convertir_numero(texto, "Valor")
    assert valor is None and mensaje
