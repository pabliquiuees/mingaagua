# ============================================================
# 📁 RUTA : src/reportes/vista_reportes.py
# 📌 ARCHIVO: vista_reportes.py
# 📝 RESUMEN: Pantalla de reportes (RF08, HU07) con Flet y diseño
#             adaptable. Genera en PDF el reporte de deudores hasta un
#             mes y el de recaudación mensual; en escritorio los abre y
#             en celular/tablet indica dónde se guardaron.
#             (Sprint 4) Filtro de entrada: el mes solo acepta números y guion.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# QUIÉN LA USA: el ADMINISTRADOR y el TESORERO (para la asamblea).
#
# CÓMO FUNCIONA:
#   1. Se escribe el mes (por defecto el actual).
#   2. Se pulsa "Generar PDF" en una de las dos tarjetas.
#   3. La pantalla pide los datos a servicio_cobros (planillas) y se los
#      entrega a generador_pdf, que dibuja el archivo.
#   4. En escritorio el PDF se abre solo; en celular se indica la ruta.
#
# Las dos tarjetas quedan lado a lado en escritorio y una debajo de otra
# en el celular (col={"xs": 12, "md": 6}).
# ============================================================

import flet as ft

from src.cobros import servicio_cobros         # para consultar las planillas
from src.reportes import generador_pdf         # para dibujar los PDF
from src.utils import ui
from src.utils.validaciones import validar_periodo


class VistaReportes:
    def __init__(self, page: ft.Page):
        self.page = page
        self.periodo = ui.campo("Mes del reporte (AAAA-MM)", ui.periodo_actual(),
                                filtro="periodo", max_largo=7)

        # Función interna que fabrica una tarjeta de reporte (ícono, título,
        # descripción y botón). Se usa dos veces para no repetir código.
        def opcion(titulo_op, detalle, icono, accion):
            return ft.Container(
                col={"xs": 12, "md": 6},
                content=ui.tarjeta(
                    ft.Row([ft.Icon(icono, color=ui.COLOR_PRIMARIO, size=32),
                            ui.texto(titulo_op, negrita=True)], spacing=12),
                    ui.texto(detalle, ui.TAM_PEQUENO, color=ui.COLOR_SECUNDARIO),
                    ft.ResponsiveRow([ui.boton("Generar PDF", lambda _e: accion(), ft.Icons.PICTURE_AS_PDF,
                                               col={"xs": 12})]),
                ),
            )

        self.control = ft.Column(
            [
                ui.titulo("Reportes para la asamblea"),
                ft.ResponsiveRow([self.periodo]),
                ft.ResponsiveRow([
                    opcion("Reporte de deudores",
                           "Socios con planillas pendientes hasta el mes indicado: meses adeudados y total.",
                           ft.Icons.WARNING_AMBER, self._deudores),
                    opcion("Recaudación mensual",
                           "Planillas pagadas del mes, valor emitido y valor recaudado.",
                           ft.Icons.ACCOUNT_BALANCE_WALLET, self._recaudacion),
                ], run_spacing=16, spacing=16),
            ],
            spacing=16, scroll=ft.ScrollMode.AUTO, expand=True,
        )

    def redibujar(self) -> None:
        """Esta pantalla no tiene tablas: la cuadrícula se adapta sola."""
        # Existe porque app_principal.py llama a redibujar() en todas las vistas.

    def _periodo(self) -> str | None:
        # Devuelve el mes escrito si es válido; si no, muestra el error y devuelve None.
        periodo = (self.periodo.value or "").strip()
        ok, msg = validar_periodo(periodo)
        if not ok:
            ui.error(self.page, msg)
            return None
        return periodo

    def _generar(self, crear_pdf) -> None:
        # "crear_pdf" es una función que recibe el período y devuelve la ruta
        # del PDF. Así el mismo manejo de errores sirve para los dos reportes.
        periodo = self._periodo()
        if not periodo:
            return
        try:
            ruta = crear_pdf(periodo)
        except servicio_cobros.ErrorCobros as e:
            ui.error(self.page, str(e))     # error al consultar las planillas
            return
        except OSError:
            # Error al escribir el archivo (por ejemplo, ya está abierto en Windows).
            ui.error(self.page, "No se pudo guardar el PDF. Cierre el archivo si está abierto e intente de nuevo.")
            return
        ui.abrir_archivo(self.page, ruta)

    def _deudores(self) -> None:
        # Todas las planillas pendientes; el generador filtra hasta el mes elegido.
        self._generar(lambda p: generador_pdf.reporte_deudores(
            servicio_cobros.listar_planillas(estado="Pendiente"), p))

    def _recaudacion(self) -> None:
        # Todas las planillas del mes (pagadas y pendientes) para el resumen.
        self._generar(lambda p: generador_pdf.reporte_recaudacion(
            servicio_cobros.listar_planillas(periodo=p), p))
