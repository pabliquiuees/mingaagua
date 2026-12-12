# ============================================================
# 📁 RUTA : src/lecturas/vista_lecturas.py
# 📌 ARCHIVO: vista_lecturas.py
# 📝 RESUMEN: Pantalla de lecturas mensuales (RF05, HU04) con Flet y
#             diseño adaptable, pensada para el lector en campo con el
#             celular o la tablet: elige el medidor (con buscador), ve la
#             lectura anterior, ingresa la actual, revisa el consumo y el
#             valor, y guarda. Lista lo registrado en el período.
#             (Sprint 4) Filtros de entrada: período solo números y guion;
#             lectura solo números con decimal; límite de caracteres.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# QUIÉN LA USA: el LECTOR DE MEDIDORES y el ADMINISTRADOR.
#
# CÓMO SE USA EN CAMPO (paso a paso):
#   1. El período ya viene con el mes actual (se puede cambiar).
#   2. Escribe parte del número de medidor o del nombre y lo elige.
#      → aparece la "Lectura anterior".
#   3. Escribe la lectura que marca el medidor.
#   4. "Calcular consumo" → muestra consumo, excedente y valor (sin guardar).
#   5. "Guardar lectura"  → guarda la lectura y genera la planilla Pendiente.
#   Abajo se ve la lista de lecturas del período.
# ============================================================

import flet as ft

from src.lecturas import servicio_lecturas as srv
from src.utils import ui

COLUMNAS = [("medidor", "Medidor"), ("socio", "Socio"), ("anterior", "Anterior"),
            ("actual", "Actual"), ("consumo", "Consumo m³"), ("valor", "Valor USD"),
            ("estado", "Planilla")]


class VistaLecturas:
    def __init__(self, page: ft.Page):
        self.page = page
        # Diccionario id (texto) → datos del medidor, para encontrar rápido el elegido.
        self.medidores: dict[str, dict] = {}
        self.lecturas: list[dict] = []

        # Al presionar Enter en el período se recarga la lista de ese mes.
        # Filtros de entrada (Sprint 4): el período solo acepta números y guion
        # (AAAA-MM, 7 caracteres) y la lectura solo números con decimal.
        self.periodo = ui.campo("Período (AAAA-MM)", ui.periodo_actual(),
                                al_enter=lambda _e: self.cargar_tabla(),
                                filtro="periodo", max_largo=7)
        # Lista con buscador (filtro=True): se escribe y se filtran las opciones.
        # Al elegir un medidor se muestra su lectura anterior.
        self.medidor = ui.lista("Medidor / socio (escriba para buscar)", [],
                                al_cambiar=lambda _e: self._mostrar_anterior(),
                                col=ui.COL_ANCHO, filtro=True)
        self.lbl_anterior = ui.texto("Lectura anterior: —", negrita=True)
        # Al presionar Enter en la lectura se calcula el consumo.
        self.lectura = ui.campo("Lectura actual (m³)", numerico=True,
                                al_enter=lambda _e: self._calcular(),
                                filtro="decimal", max_largo=10)
        # Texto verde donde aparece el resultado del cálculo.
        self.resultado = ft.Text("", size=ui.TAM_NORMAL, weight=ft.FontWeight.BOLD, color=ui.COLOR_PRIMARIO)
        self.contenedor_tabla = ft.Column()

        self.control = ft.Column(
            [
                ui.titulo("Registro de lecturas"),
                ui.tarjeta(
                    ft.ResponsiveRow([self.periodo, self.medidor], run_spacing=12),
                    self.lbl_anterior,
                    ft.ResponsiveRow([self.lectura], run_spacing=12),
                    self.resultado,
                    ft.ResponsiveRow([
                        ui.boton("Calcular consumo", lambda _e: self._calcular(), ft.Icons.CALCULATE),
                        ui.boton("Guardar lectura", lambda _e: self._guardar(), ft.Icons.SAVE),
                        ui.boton("Ver lecturas del período", lambda _e: self.cargar_tabla(),
                                 ft.Icons.LIST, color="#546E7A"),
                    ], run_spacing=8),
                ),
                ui.texto("Lecturas registradas en el período", negrita=True),
                self.contenedor_tabla,
            ],
            spacing=16, scroll=ft.ScrollMode.AUTO, expand=True,
        )
        self._cargar_medidores()
        self.cargar_tabla(actualizar=False)

    # ----------------------------------------------------------------
    def redibujar(self) -> None:
        # Lista de lecturas: tabla en escritorio/tablet, tarjetas en celular.
        self.contenedor_tabla.controls = [ui.tabla_adaptable(
            self.page, COLUMNAS, self.lecturas, titulo_tarjeta="socio",
            vacio="Aún no hay lecturas registradas en este período.")]

    def _cargar_medidores(self) -> None:
        # Llena la lista desplegable con los medidores activos.
        try:
            lista = srv.listar_medidores_activos()
        except srv.ErrorLecturas as e:
            ui.error(self.page, str(e))
            return
        self.medidores = {str(m["id"]): m for m in lista}
        # Cada opción muestra: "MED-0001 — Guamán Pilco María José (1710034065)".
        self.medidor.options = [
            ft.DropdownOption(key=str(m["id"]), text=f"{m['numero']} — {m['socio']} ({m['cedula']})")
            for m in lista
        ]
        self.medidor.value = None

    def _medidor(self) -> dict | None:
        # Devuelve el medidor elegido en la lista (o None si no hay ninguno).
        return self.medidores.get(self.medidor.value or "")

    def _mostrar_anterior(self) -> None:
        # Se ejecuta al elegir un medidor: muestra su última lectura.
        self.resultado.value = ""
        medidor = self._medidor()
        if not medidor:
            self.lbl_anterior.value = "Lectura anterior: —"
        else:
            try:
                anterior = srv.obtener_lectura_anterior(medidor["id"])
                self.lbl_anterior.value = f"Lectura anterior: {ui.numero(anterior)} m³"
            except srv.ErrorLecturas as e:
                ui.error(self.page, str(e))
        self.page.update()

    def _calcular(self) -> None:
        # HU04 criterio 1: muestra el consumo ANTES de guardar.
        medidor = self._medidor()
        if not medidor:
            ui.error(self.page, "Seleccione un medidor de la lista.")
            return
        try:
            r = srv.previsualizar(medidor["id"], self.lectura.value)
        except srv.ErrorLecturas as e:
            # Lectura menor que la anterior, texto no numérico, sin tarifa…
            self.resultado.value = ""
            ui.error(self.page, str(e))
            self.page.update()
            return
        self.resultado.value = (f"Consumo: {ui.numero(r['consumo_m3'])} m³  ·  "
                                f"Excedente: {ui.numero(r['excedente_m3'])} m³  ·  "
                                f"Valor de la planilla: {ui.numero(r['valor_total'])} USD")
        self.page.update()

    def _guardar(self) -> None:
        medidor = self._medidor()
        if not medidor:
            ui.error(self.page, "Seleccione un medidor de la lista.")
            return
        try:
            # El servicio vuelve a validar todo (período, repetida, menor) antes de guardar.
            r = srv.registrar_lectura(medidor["id"], (self.periodo.value or "").strip(), self.lectura.value)
        except srv.ErrorLecturas as e:
            ui.error(self.page, str(e))
            return
        ui.aviso(self.page, f"Lectura guardada. Consumo: {ui.numero(r['consumo_m3'])} m³. "
                            f"Planilla: {ui.numero(r['valor_total'])} USD (Pendiente).")
        # Deja el formulario listo para el siguiente medidor.
        self.lectura.value = ""
        self.resultado.value = ""
        self.medidor.value = None
        self.lbl_anterior.value = "Lectura anterior: —"
        self.cargar_tabla()

    def cargar_tabla(self, actualizar: bool = True) -> None:
        try:
            self.lecturas = srv.listar_lecturas((self.periodo.value or "").strip())
        except srv.ErrorLecturas as e:
            ui.error(self.page, str(e))
            return
        # Los números enteros se pasan a decimales para que la tabla los
        # muestre con formato 1,234.56 (ver ui.tabla_adaptable).
        for f in self.lecturas:
            for clave in ("anterior", "actual", "consumo", "valor"):
                if isinstance(f[clave], (int, float)):
                    f[clave] = float(f[clave])
        self.redibujar()
        if actualizar:
            self.page.update()
