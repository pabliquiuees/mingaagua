# ============================================================
# 📁 RUTA : src/utils/calculos.py
# 📌 ARCHIVO: calculos.py
# 📝 RESUMEN: Reglas de negocio de MingaAgua (RF05 y RF06):
#             consumo = lectura actual − lectura anterior
#             valor   = valor_base + max(0, consumo − m3_incluidos) × valor_m3_adicional
#             Se usa Decimal para evitar errores de redondeo con dinero.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# EJEMPLO DEL DOCUMENTO VISIÓN (se prueba en tests/test_calculos.py):
#   Lectura anterior 120 m³, lectura actual 138 m³ → consumo = 18 m³
#   Tarifa: base 3.00 USD, 10 m³ incluidos, 0.25 USD por m³ adicional
#   Excedente = 18 − 10 = 8 m³
#   Valor     = 3.00 + 8 × 0.25 = 5.00 USD
#
# ¿POR QUÉ Decimal Y NO float?
# Los float de la computadora guardan los números en binario y algunos
# decimales no se representan exactos: en Python 0.1 + 0.2 da
# 0.30000000000000004. Con dinero eso produce centavos de diferencia.
# Decimal trabaja en base 10, como una calculadora, y no tiene ese problema.
# ============================================================

from decimal import ROUND_HALF_UP, Decimal

# Plantilla para redondear a 2 decimales (centavos).
DOS_DECIMALES = Decimal("0.01")


def _dec(valor) -> Decimal:
    # Convierte cualquier número a Decimal pasando primero por texto:
    # Decimal(str(0.1)) = 0.1 exacto, en cambio Decimal(0.1) arrastraría
    # el error binario del float.
    return Decimal(str(valor))


def calcular_consumo(lectura_anterior, lectura_actual) -> Decimal:
    """Devuelve los m³ consumidos en el período."""
    anterior, actual = _dec(lectura_anterior), _dec(lectura_actual)
    if actual < anterior:
        # Doble seguridad: la pantalla ya lo valida, pero si alguien llama a
        # esta función con datos malos, se detiene aquí.
        raise ValueError("La lectura actual no puede ser menor que la anterior.")
    # quantize(..., ROUND_HALF_UP) = redondeo "de toda la vida": 0.005 → 0.01
    return (actual - anterior).quantize(DOS_DECIMALES, ROUND_HALF_UP)


def calcular_valor_planilla(consumo_m3, valor_base, m3_incluidos, valor_m3_adicional) -> Decimal:
    """Aplica la tarifa vigente al consumo del mes."""
    consumo = _dec(consumo_m3)
    if consumo < 0:
        raise ValueError("El consumo no puede ser negativo.")
    # Solo se cobra extra por lo que pasa de los m³ incluidos.
    # max(0, …) evita un excedente negativo cuando consumió menos de lo incluido.
    excedente = max(Decimal("0"), consumo - _dec(m3_incluidos))
    total = _dec(valor_base) + excedente * _dec(valor_m3_adicional)
    return total.quantize(DOS_DECIMALES, ROUND_HALF_UP)


def calcular_planilla(lectura_anterior, lectura_actual, tarifa: dict) -> dict:
    """Calcula consumo, excedente y total a partir de una tarifa (fila de la tabla tarifas)."""
    # "tarifa" es un diccionario tal como llega de la tabla tarifas, por ejemplo:
    # {"valor_base": 3.00, "m3_incluidos": 10, "valor_m3_adicional": 0.25, ...}
    consumo = calcular_consumo(lectura_anterior, lectura_actual)
    excedente = max(Decimal("0"), consumo - _dec(tarifa["m3_incluidos"]))
    total = calcular_valor_planilla(
        consumo, tarifa["valor_base"], tarifa["m3_incluidos"], tarifa["valor_m3_adicional"]
    )
    # Se devuelven los tres valores para mostrarlos en pantalla antes de guardar.
    return {"consumo_m3": consumo, "excedente_m3": excedente, "valor_total": total}
