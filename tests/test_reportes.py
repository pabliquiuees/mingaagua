# ============================================================
# 📁 RUTA : tests/test_reportes.py
# 📌 ARCHIVO: test_reportes.py
# 📝 RESUMEN: Pruebas de los reportes PDF (RF08, HU07) con datos de
#             ejemplo, sin conexión a Supabase. También prueba que los
#             errores técnicos se traduzcan a mensajes claros (RNF03).
# CÓMO SE EJECUTA:  pytest
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# "tmp_path" es una carpeta temporal que pytest crea para cada prueba y
# borra al final: así las pruebas no llenan el proyecto de PDF.
#
# Para saber si el archivo es un PDF de verdad se revisan sus primeros
# 5 bytes: todo PDF empieza con el texto "%PDF-".
# ============================================================

from src.reportes.generador_pdf import reporte_deudores, reporte_recaudacion
from src.utils.mensajes import mensaje_amigable

# Planillas de ejemplo con la misma forma que devuelve servicio_cobros.listar_planillas():
# María José debe septiembre y octubre (5.00 + 3.50); Luis Alberto ya pagó octubre.
PLANILLAS = [
    {"id": 1, "periodo": "2026-09", "cedula": "1710034065", "socio": "Guamán Pilco María José",
     "sector": "Barrio Central", "medidor": "MED-0001", "consumo": 18.0, "valor": 5.00,
     "estado": "Pendiente", "fecha_pago": None},
    {"id": 2, "periodo": "2026-10", "cedula": "1710034065", "socio": "Guamán Pilco María José",
     "sector": "Barrio Central", "medidor": "MED-0001", "consumo": 12.0, "valor": 3.50,
     "estado": "Pendiente", "fecha_pago": None},
    {"id": 3, "periodo": "2026-10", "cedula": "0926687856", "socio": "Mendoza Vera Luis Alberto",
     "sector": "La Loma", "medidor": "MED-0002", "consumo": 8.0, "valor": 3.00,
     "estado": "Pagado", "fecha_pago": "2026-10-28T15:20:00+00:00"},
]


def _es_pdf(ruta):
    # El archivo existe y empieza con la firma de los PDF.
    return ruta.exists() and ruta.read_bytes()[:5] == b"%PDF-"


def test_reporte_deudores_con_datos(tmp_path):
    # HU07 criterio 1: con deudores se genera el PDF con el nombre esperado.
    pendientes = [p for p in PLANILLAS if p["estado"] == "Pendiente"]
    ruta = reporte_deudores(pendientes, "2026-10", carpeta=tmp_path)
    assert _es_pdf(ruta)
    assert ruta.name == "deudores_2026-10.pdf"


def test_reporte_deudores_sin_deudores(tmp_path):
    """HU07 criterio 2: un mes sin deudores también genera el PDF y lo indica."""
    ruta = reporte_deudores([], "2026-10", carpeta=tmp_path)
    assert _es_pdf(ruta)


def test_reporte_recaudacion(tmp_path):
    ruta = reporte_recaudacion([p for p in PLANILLAS if p["periodo"] == "2026-10"],
                               "2026-10", carpeta=tmp_path)
    assert _es_pdf(ruta)


# ---------------- Mensajes claros para el usuario (RNF03) ----------------
def test_mensaje_cedula_duplicada():
    # Se simula el error que devuelve PostgreSQL al repetir una cédula.
    error = Exception('duplicate key value violates unique constraint "socios_cedula_key"')
    assert mensaje_amigable(error) == "Ya existe un socio registrado con esa cédula."


def test_mensaje_lectura_repetida():
    error = Exception('violates unique constraint "uq_lectura_medidor_periodo"')
    assert "ya tiene una lectura" in mensaje_amigable(error)


def test_mensaje_generico_no_muestra_detalles_tecnicos():
    # Un error desconocido nunca debe mostrar detalles internos al usuario.
    mensaje = mensaje_amigable(Exception("XX000 internal stack trace at line 42"))
    assert "stack" not in mensaje and "XX000" not in mensaje
