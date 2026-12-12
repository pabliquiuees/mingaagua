# ============================================================
# 📁 RUTA : src/socios/vista_socios.py
# 📌 ARCHIVO: vista_socios.py
# 📝 RESUMEN: Pantalla de socios y medidores (RF02, RF03, RF04; HU02, HU03)
#             con Flet y diseño adaptable. Buscar, registrar, editar y
#             activar/desactivar socios; asignar y retirar medidores del
#             socio seleccionado. En el celular la lista se ve en tarjetas.
#             (Sprint 4) Filtros de entrada: cédula y teléfono solo números,
#             nombres y apellidos solo letras, y límite de caracteres.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# QUIÉN LA USA: solo el ADMINISTRADOR (ver PERMISOS en src/sesion.py).
#
# PARTES DE LA PANTALLA (de arriba hacia abajo):
#   1. Buscador .............. filtra por cédula, nombres o apellidos
#   2. Lista de socios ....... tabla (escritorio/tablet) o tarjetas (celular)
#   3. Tarjeta "Nuevo socio" . formulario + Registrar / Guardar / Desactivar / Limpiar
#   4. Tarjeta "Medidores" ... medidores del socio elegido + Asignar / Retirar
#
# CÓMO SE USA: se toca un socio de la lista → sus datos pasan al formulario
# para editarlos y abajo aparecen sus medidores. "Limpiar" vuelve al modo
# "Nuevo socio".
#
# PATRÓN DE TODAS LAS VISTAS:
#   · __init__   → crea los controles y arma la pantalla en self.control
#   · redibujar()→ vuelve a dibujar la lista (al cambiar de celular a escritorio)
#   · cargar()   → pide los datos al servicio y redibuja
#   · _accion()  → llama al servicio; si falla, muestra el error en rojo
# ============================================================

import flet as ft

from src.socios import servicio_socios as srv   # la lógica (validaciones y base de datos)
from src.utils import ui                       # componentes visuales comunes

# Columnas de la lista: (campo de la tabla socios, título que se muestra).
COLUMNAS = [("cedula", "Cédula"), ("apellidos", "Apellidos"), ("nombres", "Nombres"),
            ("telefono", "Teléfono"), ("sector", "Sector"), ("estado", "Estado")]


class VistaSocios:
    def __init__(self, page: ft.Page):
        self.page = page
        self.socios: list[dict] = []        # socios que se muestran en la lista
        self.socio: dict | None = None      # socio seleccionado (None = modo "Nuevo")
        self.medidores: list[dict] = []     # medidores del socio seleccionado

        # --- Búsqueda ---
        self.buscar = ui.campo("Buscar por cédula, nombres o apellidos", col={"xs": 12, "sm": 8, "lg": 6},
                               al_enter=lambda _e: self.cargar(),
                               filtro="busqueda", max_largo=60)
        self.btn_buscar = ui.boton("Buscar", lambda _e: self.cargar(), ft.Icons.SEARCH,
                                   col={"xs": 12, "sm": 4, "lg": 2})

        # --- Formulario ---
        # El asterisco (*) indica campo obligatorio.
        # Filtros de entrada (Sprint 4): la cédula y el teléfono solo aceptan
        # números (máximo 10); nombres y apellidos solo letras, tildes, ñ y
        # espacios; el sector acepta letras, números y signos de dirección.
        self.cedula = ui.campo("Cédula *", ayuda="10 dígitos", numerico=True,
                               filtro="digitos", max_largo=10)
        self.nombres = ui.campo("Nombres *", filtro="letras", max_largo=80)
        self.apellidos = ui.campo("Apellidos *", filtro="letras", max_largo=80)
        self.telefono = ui.campo("Teléfono", ayuda="09XXXXXXXX", numerico=True,
                                 filtro="digitos", max_largo=10)
        self.sector = ui.campo("Sector / barrio", filtro="texto", max_largo=80)
        self.lbl_form = ui.texto("Nuevo socio", negrita=True)   # cambia a "Editando: ..."
        # Este botón cambia su texto entre "Desactivar" y "Activar" según el socio.
        self.btn_estado = ui.boton("Desactivar", lambda _e: self._cambiar_estado(),
                                   ft.Icons.BLOCK, color="#6D4C41")

        # --- Medidores ---
        self.lbl_medidores = ui.texto("Medidores: seleccione un socio", negrita=True)
        self.lista_medidores = ft.Column(spacing=4)
        # Número de medidor: solo letras sin tilde, números y guion (MED-0001), máximo 30.
        self.numero_medidor = ui.campo("N.º de medidor nuevo", ayuda="MED-0001",
                                       filtro="codigo", max_largo=30, mayusculas=True)
        self.retiro = ui.lista("Medidor a retirar", [])   # se llena al elegir un socio

        # Espacio donde se dibuja la lista; se vacía y se vuelve a llenar en redibujar().
        self.contenedor_tabla = ft.Column()
        # Armado final de la pantalla. scroll=AUTO permite desplazarse hacia abajo.
        self.control = ft.Column(
            [
                ui.titulo("Socios y medidores"),
                ft.ResponsiveRow([self.buscar, self.btn_buscar], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                self.contenedor_tabla,
                ui.tarjeta(
                    self.lbl_form,
                    ft.ResponsiveRow([self.cedula, self.nombres, self.apellidos,
                                      self.telefono, self.sector], run_spacing=12),
                    ft.ResponsiveRow([
                        ui.boton("Registrar nuevo", lambda _e: self._registrar(), ft.Icons.PERSON_ADD),
                        ui.boton("Guardar cambios", lambda _e: self._actualizar(), ft.Icons.SAVE),
                        self.btn_estado,
                        ui.boton("Limpiar", lambda _e: self._limpiar(), ft.Icons.CLEAR, color="#546E7A"),
                    ], run_spacing=8),
                ),
                ui.tarjeta(
                    self.lbl_medidores,
                    self.lista_medidores,
                    ft.ResponsiveRow([
                        self.numero_medidor,
                        ui.boton("Asignar medidor", lambda _e: self._asignar_medidor(), ft.Icons.ADD),
                    ], run_spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.ResponsiveRow([
                        self.retiro,
                        ui.boton("Retirar medidor", lambda _e: self._retirar_medidor(),
                                 ft.Icons.REMOVE_CIRCLE_OUTLINE, color="#6D4C41"),
                    ], run_spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ),
            ],
            spacing=16, scroll=ft.ScrollMode.AUTO, expand=True,
        )
        # Primera carga de socios. actualizar=False porque la pantalla todavía
        # no está agregada a la ventana (la agrega app_principal.py).
        self.cargar(actualizar=False)

    # ----------------------------------------------------------------
    def redibujar(self) -> None:
        # Dibuja la lista como tabla o tarjetas según el tamaño de pantalla,
        # resaltando el socio seleccionado.
        self.contenedor_tabla.controls = [ui.tabla_adaptable(
            self.page, COLUMNAS, self.socios, al_seleccionar=self._seleccionar,
            seleccionado=self.socio["id"] if self.socio else None,
            titulo_tarjeta="apellidos", vacio="No se encontraron socios.")]

    def cargar(self, actualizar: bool = True) -> None:
        # Pide los socios al servicio usando el texto del buscador.
        try:
            self.socios = srv.listar_socios(self.buscar.value)
        except srv.ErrorSocios as e:
            ui.error(self.page, str(e))
            return
        self.redibujar()
        if actualizar:
            self.page.update()

    def _datos(self) -> dict:
        # Junta lo escrito en el formulario en un diccionario para el servicio.
        return {"cedula": self.cedula.value, "nombres": self.nombres.value,
                "apellidos": self.apellidos.value, "telefono": self.telefono.value,
                "sector": self.sector.value}

    def _seleccionar(self, socio: dict) -> None:
        # Se ejecuta al tocar un socio en la lista: copia sus datos al formulario.
        self.socio = socio
        self.cedula.value = socio["cedula"]
        self.nombres.value = socio["nombres"]
        self.apellidos.value = socio["apellidos"]
        self.telefono.value = socio.get("telefono") or ""
        self.sector.value = socio.get("sector") or ""
        self.lbl_form.value = f"Editando: {socio['apellidos']} {socio['nombres']}"
        self.btn_estado.content = "Desactivar" if socio["estado"] == "activo" else "Activar"
        self._cargar_medidores()
        self.redibujar()      # para resaltar la fila elegida
        self.page.update()

    def _cargar_medidores(self) -> None:
        if not self.socio:
            return
        try:
            self.medidores = srv.listar_medidores(self.socio["id"])
        except srv.ErrorSocios as e:
            ui.error(self.page, str(e))
            return
        self.lbl_medidores.value = f"Medidores de {self.socio['apellidos']} {self.socio['nombres']}"
        # Una línea por medidor; si no tiene ninguno, se muestra un aviso
        # (la lista vacía [] es "falsa", por eso funciona el "or").
        self.lista_medidores.controls = [
            ui.texto(f"{m['numero']}  ·  {m['estado']}  ·  instalado el {m['fecha_instalacion']}", ui.TAM_PEQUENO)
            for m in self.medidores
        ] or [ui.texto("Sin medidores asignados.", ui.TAM_PEQUENO, color=ui.COLOR_SECUNDARIO)]
        # Solo los medidores activos se pueden retirar.
        activos = [m for m in self.medidores if m["estado"] == "activo"]
        self.retiro.options = [ft.DropdownOption(key=str(m["id"]), text=m["numero"]) for m in activos]
        self.retiro.value = None

    def _registrar(self) -> None:
        # HU02: el servicio valida la cédula y que no esté repetida.
        try:
            socio = srv.registrar_socio(self._datos())
        except srv.ErrorSocios as e:
            ui.error(self.page, str(e))    # muestra el motivo del rechazo
            return
        ui.aviso(self.page, f"Socio {socio['apellidos']} {socio['nombres']} registrado y activo.")
        self._limpiar(actualizar=False)
        self.cargar()

    def _actualizar(self) -> None:
        if not self.socio:
            ui.error(self.page, "Seleccione un socio de la lista para editarlo.")
            return
        try:
            srv.actualizar_socio(self.socio["id"], self._datos())
        except srv.ErrorSocios as e:
            ui.error(self.page, str(e))
            return
        ui.aviso(self.page, "Datos del socio actualizados.")
        self.cargar()

    def _cambiar_estado(self) -> None:
        if not self.socio:
            ui.error(self.page, "Seleccione un socio de la lista.")
            return
        socio = self.socio
        activar = socio["estado"] != "activo"   # si está inactivo, el botón lo activa
        accion = "activar" if activar else "desactivar"

        # Función que se ejecutará SOLO si el usuario confirma con "Sí".
        def ejecutar():
            try:
                srv.cambiar_estado_socio(socio["id"], activar)
            except srv.ErrorSocios as e:
                ui.error(self.page, str(e))
                return
            ui.aviso(self.page, f"Socio {'activado' if activar else 'desactivado'}.")
            self._limpiar(actualizar=False)
            self.cargar()

        ui.confirmar(self.page, f"¿Desea {accion} al socio {socio['apellidos']} {socio['nombres']}?", ejecutar)

    def _asignar_medidor(self) -> None:
        # HU03: el servicio verifica que el socio esté activo y que el número sea nuevo.
        if not self.socio:
            ui.error(self.page, "Seleccione primero un socio.")
            return
        try:
            medidor = srv.asignar_medidor(self.socio["id"], self.numero_medidor.value)
        except srv.ErrorSocios as e:
            ui.error(self.page, str(e))
            return
        ui.aviso(self.page, f"Medidor {medidor['numero']} asignado correctamente.")
        self.numero_medidor.value = ""
        self._cargar_medidores()
        self.page.update()

    def _retirar_medidor(self) -> None:
        if not self.retiro.value:
            ui.error(self.page, "Seleccione el medidor que desea retirar.")
            return
        medidor_id = int(self.retiro.value)   # la lista guarda el id como texto
        # Busca el número del medidor elegido para mostrarlo en la pregunta.
        numero = next((m["numero"] for m in self.medidores if m["id"] == medidor_id), "")

        def ejecutar():
            try:
                srv.retirar_medidor(medidor_id)
            except srv.ErrorSocios as e:
                ui.error(self.page, str(e))
                return
            ui.aviso(self.page, f"Medidor {numero} retirado.")
            self._cargar_medidores()
            self.page.update()

        ui.confirmar(self.page, f"¿Retirar el medidor {numero}? Ya no aparecerá para tomar lecturas.", ejecutar)

    def _limpiar(self, actualizar: bool = True) -> None:
        # Vuelve la pantalla al modo "Nuevo socio": sin selección y campos vacíos.
        self.socio = None
        self.medidores = []
        for c in (self.cedula, self.nombres, self.apellidos, self.telefono, self.sector, self.numero_medidor):
            c.value = ""
        self.lbl_form.value = "Nuevo socio"
        self.btn_estado.content = "Desactivar"
        self.lbl_medidores.value = "Medidores: seleccione un socio"
        self.lista_medidores.controls = []
        self.retiro.options = []
        self.retiro.value = None
        self.redibujar()
        if actualizar:
            self.page.update()
