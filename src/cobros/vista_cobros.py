# ============================================================
# 📁 RUTA : src/cobros/vista_cobros.py
# 📌 ARCHIVO: vista_cobros.py
# 📝 RESUMEN: Pantalla de cobro de planillas (RF06, HU06) con Flet y
#             diseño adaptable. Filtra por estado, período y socio;
#             al tocar una planilla pendiente pide confirmación y
#             registra el pago. En el celular se ve en tarjetas.
#             (Sprint 4) Filtros de entrada: período solo números y guion;
#             búsqueda solo letras, números y espacios.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# QUIÉN LA USA: el TESORERO y el ADMINISTRADOR.
#
# CÓMO SE USA:
#   1. Por defecto muestra las planillas "Pendiente".
#   2. Se puede filtrar por estado, período (AAAA-MM) o cédula/nombre.
#   3. Se toca una planilla → aparece su resumen en la tarjeta.
#   4. "Registrar pago" → confirma "¿Registrar el pago de 5.00 USD…?" → Sí.
#   5. La planilla pasa a "Pagado" con fecha y usuario, y la lista se actualiza.
#   Arriba de la lista se ve cuántas planillas hay y el total en USD.
# ============================================================

import flet as ft

from src.cobros import servicio_cobros as srv
from src.utils import ui

COLUMNAS = [("periodo", "Período"), ("cedula", "Cédula"), ("socio", "Socio"),
            ("medidor", "Medidor"), ("consumo", "m³"), ("valor", "Valor USD"),
            ("estado", "Estado"), ("fecha_pago", "Fecha de pago")]


class VistaCobros:
    def __init__(self, page: ft.Page):
        self.page = page
        self.planillas: list[dict] = []
        self.elegida: dict | None = None   # planilla seleccionada para cobrar

        # --- Filtros ---
        # Al cambiar el estado en la lista se recarga automáticamente.
        self.estado = ui.lista("Estado", [("Pendiente", "Pendiente"), ("Pagado", "Pagado"),
                                          ("Todas", "Todas")], al_cambiar=lambda _e: self.cargar(),
                               col={"xs": 12, "sm": 4, "lg": 2})
        self.estado.value = "Pendiente"
        self.periodo = ui.campo("Período", ayuda="AAAA-MM", col={"xs": 12, "sm": 4, "lg": 2},
                                al_enter=lambda _e: self.cargar(),
                                filtro="periodo", max_largo=7)
        self.texto = ui.campo("Cédula o nombre del socio", col={"xs": 12, "sm": 4, "lg": 5},
                              al_enter=lambda _e: self.cargar(),
                              filtro="busqueda", max_largo=60)
        self.total = ui.texto("", negrita=True)   # "N planillas · Total: X USD"
        self.lbl_elegida = ui.texto("Toque una planilla de la lista para cobrarla.", color=ui.COLOR_SECUNDARIO)
        self.contenedor_tabla = ft.Column()

        self.control = ft.Column(
            [
                ui.titulo("Cobro de planillas"),
                ft.ResponsiveRow([self.estado, self.periodo, self.texto,
                                  ui.boton("Filtrar", lambda _e: self.cargar(), ft.Icons.FILTER_ALT,
                                           col={"xs": 12, "sm": 12, "lg": 3})],
                                 run_spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ui.tarjeta(
                    self.lbl_elegida,
                    ft.ResponsiveRow([ui.boton("Registrar pago", lambda _e: self._pagar(), ft.Icons.PAYMENTS)]),
                ),
                self.total,
                self.contenedor_tabla,
            ],
            spacing=16, scroll=ft.ScrollMode.AUTO, expand=True,
        )
        self.cargar(actualizar=False)

    # ----------------------------------------------------------------
    def redibujar(self) -> None:
        self.contenedor_tabla.controls = [ui.tabla_adaptable(
            self.page, COLUMNAS, self.planillas, al_seleccionar=self._seleccionar,
            seleccionado=self.elegida["id"] if self.elegida else None,
            titulo_tarjeta="socio", vacio="No hay planillas con esos filtros.")]

    def cargar(self, actualizar: bool = True) -> None:
        estado = self.estado.value or "Pendiente"
        try:
            self.planillas = srv.listar_planillas(
                estado=None if estado == "Todas" else estado,          # None = sin filtro
                periodo=(self.periodo.value or "").strip() or None,    # vacío = todos los meses
                texto=self.texto.value or "",
            )
        except srv.ErrorCobros as e:
            ui.error(self.page, str(e))
            return
        # Fecha legible: "2026-10-28T15:20:00+00:00" → "2026-10-28 15:20".
        for f in self.planillas:
            f["fecha_pago"] = (f["fecha_pago"] or "")[:16].replace("T", " ")
        self.elegida = None
        self.lbl_elegida.value = "Toque una planilla de la lista para cobrarla."
        # Suma de los valores de las planillas visibles.
        total = sum(f["valor"] for f in self.planillas)
        self.total.value = f"{len(self.planillas)} planillas  ·  Total: {ui.numero(total)} USD"
        self.redibujar()
        if actualizar:
            self.page.update()

    def _seleccionar(self, planilla: dict) -> None:
        # Al tocar una planilla se muestra su resumen y se resalta en la lista.
        self.elegida = planilla
        self.lbl_elegida.value = (f"{planilla['socio']}  ·  período {planilla['periodo']}  ·  "
                                  f"{ui.numero(planilla['valor'])} USD  ·  {planilla['estado']}")
        self.redibujar()
        self.page.update()

    def _pagar(self) -> None:
        p = self.elegida
        if not p:
            ui.error(self.page, "Seleccione una planilla de la lista.")
            return
        # HU06-2: primer control en pantalla (el segundo está en la base de datos).
        if p["estado"] == "Pagado":
            ui.error(self.page, "Esta planilla ya fue pagada. No se puede cobrar otra vez.")
            return

        # Se ejecuta solo si el tesorero confirma con "Sí".
        def ejecutar():
            try:
                srv.registrar_pago(p["id"])
            except srv.ErrorCobros as e:
                ui.error(self.page, str(e))
                return
            ui.aviso(self.page, "Pago registrado. La planilla quedó en estado «Pagado».")
            self.cargar()

        ui.confirmar(self.page, f"¿Registrar el pago de {ui.numero(p['valor'])} USD de "
                                f"{p['socio']} (período {p['periodo']})?", ejecutar)
