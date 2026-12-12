# ============================================================
# 📁 RUTA : src/reportes/generador_pdf.py
# 📌 ARCHIVO: generador_pdf.py
# 📝 RESUMEN: Genera los reportes PDF (RF08, HU07) con fpdf2:
#             1) Deudores hasta un mes: socio, meses adeudados y total.
#             2) Recaudación mensual: planillas pagadas del período.
#             Las funciones reciben datos ya consultados, así se pueden
#             probar sin conexión a Supabase. El encabezado lleva el logo
#             de MingaAgua y sus colores.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿CÓMO SE DIBUJA UN PDF CON fpdf2?
# Se imagina una hoja A4 y un "cursor" que avanza:
#   pdf.cell(ancho, alto, "texto")  → escribe una celda y mueve el cursor a la derecha
#   pdf.ln()                        → salta a la línea siguiente
#   pdf.set_font / set_text_color   → cambia letra y color de lo que sigue
#   pdf.output("archivo.pdf")       → guarda el archivo
# Las medidas están en milímetros. La hoja A4 mide 210 × 297 mm.
#
# DISEÑO DE CADA PÁGINA (lo hacen header() y footer() automáticamente):
#   ┌──────────────────────────────────────────────┐
#   │ Nombre de la junta (verde)        [LOGO]     │
#   │ Título del reporte                           │
#   │ Subtítulo (período)                          │
#   │ ──────────── línea verde ─────────────────── │
#   │  tabla con encabezado verde y filas cebra    │
#   │                                              │
#   │ MingaAgua · Generado el …   Página 1 de N    │
#   └──────────────────────────────────────────────┘
#
# CRITERIOS DE ACEPTACIÓN (HU07):
#   1. Dado un mes → el PDF muestra socio, meses adeudados y total.
#   2. Mes sin deudores → el PDF lo indica con un mensaje.
# ============================================================

from collections import defaultdict   # diccionario que crea valores por defecto
from datetime import datetime
from pathlib import Path

from fpdf import FPDF                 # librería para crear PDF
from fpdf.enums import XPos, YPos     # hacia dónde se mueve el cursor después de una celda

from src import config

VERDE = (2, 103, 93)        # verde agua del logo
AZUL_NOCHE = (1, 31, 52)    # azul de "Minga" en el logo
GRIS = (236, 239, 241)      # color de las filas pares (efecto "cebra")
LOGO_PDF = config.RAIZ_PROYECTO / "assets" / "logo_pdf.png"
# Atajo: después de la celda, el cursor baja a la siguiente línea, al margen izquierdo.
SIG = {"new_x": XPos.LMARGIN, "new_y": YPos.NEXT}


class _Reporte(FPDF):
    """Hoja A4 con el encabezado y el pie de MingaAgua; la usan los dos reportes."""
    # Al heredar de FPDF, basta con definir header() y footer(): fpdf2 los
    # llama solos en cada página nueva.

    def __init__(self, titulo: str, subtitulo: str):
        super().__init__(orientation="P", unit="mm", format="A4")   # vertical, en mm
        self.titulo, self.subtitulo = titulo, subtitulo
        self.set_auto_page_break(auto=True, margin=18)   # salta de página solo, dejando 18 mm abajo
        self.alias_nb_pages()                            # permite escribir "de {nb}" = total de páginas
        self.add_page()

    def header(self):
        ancho_texto = self.epw - 55  # deja espacio a la derecha para el logo
        # epw = ancho útil de la página (sin márgenes).
        if LOGO_PDF.exists():
            self.image(str(LOGO_PDF), x=self.w - self.r_margin - 50, y=9, w=50)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*VERDE)                 # el * separa la tupla en (r, g, b)
        self.cell(ancho_texto, 8, config.NOMBRE_JUNTA, **SIG)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(*AZUL_NOCHE)
        self.cell(ancho_texto, 7, self.titulo, **SIG)
        self.set_font("Helvetica", "", 9)
        self.cell(ancho_texto, 5, self.subtitulo, **SIG)
        # Línea verde separadora bajo el encabezado.
        self.set_draw_color(*VERDE)
        self.set_line_width(0.6)
        self.line(self.l_margin, self.get_y() + 2, self.w - self.r_margin, self.get_y() + 2)
        self.set_draw_color(0, 0, 0)
        self.set_line_width(0.2)
        self.ln(6)

    def footer(self):
        self.set_y(-13)     # 13 mm antes del final de la hoja
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(110, 110, 110)
        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.cell(0, 5, f"{config.APP_NOMBRE} · Generado el {fecha}", align="L")
        self.cell(0, 5, f"Página {self.page_no()} de {{nb}}", align="R")

    def tabla(self, columnas: list[tuple[str, int, str]], filas: list[list[str]]):
        # columnas = [(título, ancho en mm, alineación "L"/"C"/"R"), ...]
        # Encabezado: fondo verde y letra blanca en negrita.
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(*VERDE)
        self.set_text_color(255, 255, 255)
        for titulo, ancho, _ in columnas:
            self.cell(ancho, 7, titulo, border=1, align="C", fill=True)
        self.ln()
        # Filas: alternan blanco y gris para leer mejor (efecto cebra).
        self.set_font("Helvetica", "", 9)
        self.set_text_color(0, 0, 0)
        for i, fila in enumerate(filas):
            self.set_fill_color(*(GRIS if i % 2 else (255, 255, 255)))
            for (_, ancho, alin), valor in zip(columnas, fila):
                # [:60] corta textos muy largos para que no se salgan de la celda.
                self.cell(ancho, 6, str(valor)[:60], border=1, align=alin, fill=True)
            self.ln()

    def mensaje(self, texto: str):
        # Mensaje centrado en cursiva (por ejemplo, "No existen socios con…").
        self.ln(4)
        self.set_font("Helvetica", "I", 11)
        self.multi_cell(0, 7, texto, align="C")

    def total(self, etiqueta: str, valor: float):
        # Línea de total alineada a la derecha, en negrita.
        self.ln(2)
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 7, f"{etiqueta}: {valor:,.2f} USD", align="R", **SIG)


def _destino(nombre: str, carpeta: Path | None) -> Path:
    # Carpeta donde se guarda el PDF: la indicada (en las pruebas, una
    # carpeta temporal) o reportes_generados/ de la raíz del proyecto.
    carpeta = carpeta or config.CARPETA_REPORTES
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta / nombre


def reporte_deudores(planillas_pendientes: list[dict], hasta_periodo: str,
                     carpeta: Path | None = None) -> Path:
    """HU07: agrupa las planillas pendientes por socio hasta el período dado."""
    # 1. Agrupar por cédula. defaultdict crea {"meses": [], "total": 0.0}
    #    automáticamente la primera vez que aparece un socio.
    por_socio: dict[str, dict] = defaultdict(lambda: {"meses": [], "total": 0.0})
    for p in planillas_pendientes:
        # Los períodos AAAA-MM se pueden comparar como texto: "2026-09" < "2026-10".
        if p["periodo"] > hasta_periodo:
            continue
        clave = p["cedula"]
        por_socio[clave]["socio"] = p["socio"]
        por_socio[clave]["sector"] = p.get("sector", "")
        por_socio[clave]["meses"].append(p["periodo"])
        por_socio[clave]["total"] += p["valor"]

    # 2. Dibujar el PDF.
    pdf = _Reporte("Reporte de deudores", f"Planillas pendientes hasta {hasta_periodo}")
    if not por_socio:
        # HU07 criterio 2: mes sin deudores.
        pdf.mensaje(f"No existen socios con planillas pendientes hasta {hasta_periodo}.")
    else:
        filas, gran_total = [], 0.0
        # Orden: primero quien más debe (el signo menos invierte el orden).
        for cedula, d in sorted(por_socio.items(), key=lambda x: -x[1]["total"]):
            meses = sorted(d["meses"])
            filas.append([cedula, d["socio"], d["sector"], len(meses),
                          ", ".join(meses), f"{d['total']:.2f}"])
            gran_total += d["total"]
        # Anchos en mm: suman 180 y caben en los 190 mm útiles de la hoja A4
        # (210 mm menos 10 mm de margen a cada lado).
        pdf.tabla([("Cédula", 24, "C"), ("Socio", 50, "L"), ("Sector", 28, "L"),
                   ("Meses", 14, "C"), ("Períodos", 42, "L"), ("Total USD", 22, "R")], filas)
        # "1 socio" / "3 socios" (singular o plural).
        cantidad = f"{len(filas)} socio" + ("" if len(filas) == 1 else "s")
        pdf.total(f"Total adeudado ({cantidad})", gran_total)

    # 3. Guardar el archivo, por ejemplo: reportes_generados/deudores_2026-10.pdf
    ruta = _destino(f"deudores_{hasta_periodo}.pdf", carpeta)
    pdf.output(str(ruta))
    return ruta


def reporte_recaudacion(planillas_del_periodo: list[dict], periodo: str,
                        carpeta: Path | None = None) -> Path:
    """Recaudación del mes: planillas pagadas y resumen emitido/cobrado."""
    # emitido = todo lo que se facturó en el mes; cobrado = lo que ya se pagó.
    pagadas = [p for p in planillas_del_periodo if p["estado"] == "Pagado"]
    emitido = sum(p["valor"] for p in planillas_del_periodo)
    cobrado = sum(p["valor"] for p in pagadas)

    pdf = _Reporte("Reporte de recaudación mensual", f"Período {periodo}")
    if not pagadas:
        pdf.mensaje(f"No se registraron pagos de planillas del período {periodo}.")
    else:
        # [:10] deja solo la fecha AAAA-MM-DD (sin la hora).
        filas = [[p["cedula"], p["socio"], p["medidor"], f"{p['consumo']:.2f}",
                  (p["fecha_pago"] or "")[:10], f"{p['valor']:.2f}"] for p in pagadas]
        pdf.tabla([("Cédula", 24, "C"), ("Socio", 58, "L"), ("Medidor", 26, "C"),
                   ("m³", 18, "R"), ("Fecha pago", 26, "C"), ("Valor USD", 28, "R")], filas)
    # Cuadro resumen al final (siempre se muestra, aunque no haya pagos).
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 10)
    for etiqueta, valor in (("Planillas emitidas", f"{len(planillas_del_periodo)}"),
                            ("Valor emitido", f"{emitido:,.2f} USD"),
                            ("Valor recaudado", f"{cobrado:,.2f} USD"),
                            ("Pendiente de cobro", f"{emitido - cobrado:,.2f} USD")):
        pdf.cell(60, 6, etiqueta, border=1)
        pdf.cell(40, 6, valor, border=1, align="R", **SIG)

    ruta = _destino(f"recaudacion_{periodo}.pdf", carpeta)
    pdf.output(str(ruta))
    return ruta
