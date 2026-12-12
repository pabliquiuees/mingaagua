# ============================================================
# 📁 RUTA : src/cobros/vista_tarifas.py
# 📌 ARCHIVO: vista_tarifas.py
# 📝 RESUMEN: Pantalla de configuración de la tarifa (RF07, HU05) con
#             Flet y diseño adaptable. Muestra la tarifa activa y su
#             historial; al guardar una nueva, esta se activa y la
#             anterior queda como historial.
#             (Sprint 4) Filtros de entrada: los valores en dinero solo
#             aceptan números con decimal y los m³ incluidos solo números.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# QUIÉN LA USA: solo el ADMINISTRADOR (lo aprobado por la asamblea).
#
# PARTES DE LA PANTALLA:
#   · Texto verde con la tarifa activa actual.
#   · Tarjeta "Nueva tarifa": valor base, m³ incluidos, USD por m³ adicional.
#   · Historial: todas las tarifas, la activa y las históricas.
#
# Comparte el servicio con Cobros (servicio_cobros.py) porque la tarifa
# es parte del cálculo de lo que se cobra.
# ============================================================

import flet as ft

from src.cobros import servicio_cobros as srv
from src.utils import ui

# "activa_txt" no existe en la base: se calcula en cargar() como "Activa"/"Histórica".
COLUMNAS = [("vigente_desde", "Vigente desde"), ("valor_base", "Valor base USD"),
            ("m3_incluidos", "m³ incluidos"), ("valor_m3_adicional", "USD por m³ adicional"),
            ("activa_txt", "Estado")]


class VistaTarifas:
    def __init__(self, page: ft.Page):
        self.page = page
        self.tarifas: list[dict] = []

        self.lbl_activa = ft.Text("", size=ui.TAM_NORMAL, weight=ft.FontWeight.BOLD, color=ui.COLOR_PRIMARIO)
        # Los ejemplos grises (3.00, 10, 0.25) son la tarifa del Documento Visión.
        # Filtros de entrada: dinero con decimal (máx. 8 caracteres) y m³ enteros (máx. 4).
        self.base = ui.campo("Valor base (USD)", ayuda="3.00", numerico=True,
                             filtro="decimal", max_largo=8)
        self.incluidos = ui.campo("m³ incluidos", ayuda="10", numerico=True,
                                  filtro="digitos", max_largo=4)
        self.adicional = ui.campo("USD por m³ adicional", ayuda="0.25", numerico=True,
                                  filtro="decimal", max_largo=8)
        self.contenedor_tabla = ft.Column()

        self.control = ft.Column(
            [
                ui.titulo("Tarifa del servicio"),
                self.lbl_activa,
                ui.tarjeta(
                    ui.texto("Nueva tarifa", negrita=True),
                    ft.ResponsiveRow([self.base, self.incluidos, self.adicional], run_spacing=12),
                    # Explica HU05-2 al usuario: lo ya cobrado no cambia.
                    ui.texto("Las planillas ya generadas conservan su valor; la nueva tarifa se aplica "
                             "a las lecturas que se registren desde ahora.", ui.TAM_PEQUENO,
                             color=ui.COLOR_SECUNDARIO),
                    ft.ResponsiveRow([ui.boton("Guardar y activar", lambda _e: self._guardar(), ft.Icons.SAVE)]),
                ),
                ui.texto("Historial de tarifas", negrita=True),
                self.contenedor_tabla,
            ],
            spacing=16, scroll=ft.ScrollMode.AUTO, expand=True,
        )
        self.cargar(actualizar=False)

    def redibujar(self) -> None:
        self.contenedor_tabla.controls = [ui.tabla_adaptable(
            self.page, COLUMNAS, self.tarifas, titulo_tarjeta="vigente_desde",
            vacio="Todavía no se ha registrado ninguna tarifa.")]

    def cargar(self, actualizar: bool = True) -> None:
        try:
            self.tarifas = srv.listar_tarifas()
        except srv.ErrorCobros as e:
            ui.error(self.page, str(e))
            return
        for t in self.tarifas:
            # Texto legible para la columna Estado.
            t["activa_txt"] = "Activa" if t["activa"] else "Histórica"
            # Se pasan a decimal para mostrarlos con formato 0.25 / 3.00.
            for clave in ("valor_base", "m3_incluidos", "valor_m3_adicional"):
                t[clave] = float(t[clave])
        # next(...) devuelve la primera tarifa activa o None si no hay ninguna.
        activa = next((t for t in self.tarifas if t["activa"]), None)
        if activa:
            # ":g" muestra 10.0 como "10" (sin decimales innecesarios).
            self.lbl_activa.value = (f"Tarifa activa: {ui.numero(activa['valor_base'])} USD con "
                                     f"{activa['m3_incluidos']:g} m³ incluidos y "
                                     f"{ui.numero(activa['valor_m3_adicional'])} USD por m³ adicional.")
        else:
            self.lbl_activa.value = "No hay tarifa activa. Registre una para poder generar planillas."
        self.redibujar()
        if actualizar:
            self.page.update()

    def _guardar(self) -> None:
        # Se pide confirmación porque cambia lo que se cobrará desde ahora.
        def ejecutar():
            try:
                srv.crear_tarifa(self.base.value, self.incluidos.value, self.adicional.value)
            except srv.ErrorCobros as e:
                ui.error(self.page, str(e))
                return
            for c in (self.base, self.incluidos, self.adicional):
                c.value = ""
            ui.aviso(self.page, "Nueva tarifa activada.")
            self.cargar()

        ui.confirmar(self.page, "¿Activar esta nueva tarifa? La tarifa actual pasará al historial.", ejecutar)
