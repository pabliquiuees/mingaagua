# ============================================================
# 📁 RUTA : src/login/ventana_login.py
# 📌 ARCHIVO: ventana_login.py
# 📝 RESUMEN: Pantalla de inicio de sesión (RF01, HU01) con Flet y el
#             logo de MingaAgua.
#             Tarjeta centrada que ocupa todo el ancho en el celular y
#             420 px en tablet/escritorio. Si los datos son correctos
#             llama a `al_ingresar(usuario)`; si no, muestra el motivo.
#             Debajo muestra el equipo de desarrollo del proyecto.
#             (Sprint 4) Filtros de entrada: el correo no acepta espacios
#             ni caracteres no válidos; límite de caracteres en ambos campos.
#             (Sprint 4, CC-06) Diseño mejorado: tarjeta con borde y sombra,
#             subtítulo del sistema y botón de ingreso de ancho completo.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# QUÉ SE VE EN PANTALLA (de arriba hacia abajo):
#   [ Logo MingaAgua ]
#   Nombre de la junta
#   [ Correo electrónico ]
#   [ Contraseña  👁 ]
#   [      Ingresar      ]
#   (círculo de carga) mensaje de error en rojo
#   ---------------------------------------------
#   Equipo de desarrollo: los 5 integrantes, asignatura y universidad
#
# CRITERIOS DE ACEPTACIÓN QUE CUMPLE (HU01):
#   1. Datos correctos  → entra y ve el menú de su rol (lo hace al_ingresar).
#   2. Contraseña mala  → muestra el mensaje y NO deja entrar.
# ============================================================

import flet as ft

from src import config
from src.login.servicio_auth import ErrorAutenticacion, iniciar_sesion
from src.utils import ui


class PantallaLogin:
    def __init__(self, page: ft.Page, al_ingresar):
        self.page = page
        # Función que se llamará cuando el ingreso sea correcto (la define src/main.py).
        self.al_ingresar = al_ingresar

        # --- Controles del formulario ---
        # Al presionar Enter en el correo, el cursor salta a la contraseña.
        # Filtro de entrada (Sprint 4): solo letras sin tilde, números y @ . _ + -
        self.correo = ui.campo("Correo electrónico", col={"xs": 12},
                               al_enter=lambda _e: self.contrasena.focus(),
                               filtro="correo", max_largo=100)
        self.correo.keyboard_type = ft.KeyboardType.EMAIL   # teclado con @ en el celular
        # Al presionar Enter en la contraseña, se intenta ingresar.
        self.contrasena = ui.campo("Contraseña", clave=True, col={"xs": 12},
                                   al_enter=lambda _e: self._ingresar(),
                                   max_largo=64)
        self.mensaje = ft.Text("", color=ui.COLOR_ERROR, size=ui.TAM_PEQUENO)  # errores en rojo
        self.boton = ft.FilledButton(content="Ingresar", on_click=lambda _e: self._ingresar(),
                                     bgcolor=ui.COLOR_PRIMARIO, col={"xs": 12})
        self.cargando = ft.ProgressRing(width=22, visible=False)   # se ve mientras se verifica

        # --- Armado de la tarjeta blanca con el formulario ---
        formulario = ft.Column(
            [
                ui.logo(300),
                ui.texto(config.NOMBRE_JUNTA, ui.TAM_NORMAL, color=ui.COLOR_SECUNDARIO),
                # (Sprint 4, CC-06) Subtítulo que explica qué es el sistema.
                ui.texto("Sistema de gestión de agua potable", ui.TAM_PEQUENO, negrita=True,
                         color=ui.COLOR_PRIMARIO),
                ft.ResponsiveRow([self.correo, self.contrasena, self.boton], run_spacing=12),
                ft.Row([self.cargando, self.mensaje], alignment=ft.MainAxisAlignment.CENTER),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12, tight=True,
        )
        # (Sprint 4, CC-06) Borde suave, sombra y una franja verde arriba.
        self.tarjeta = ft.Container(content=formulario, padding=ft.Padding.all(28),
                                    bgcolor=ft.Colors.WHITE, border_radius=ft.BorderRadius.all(16),
                                    border=ft.Border(top=ft.BorderSide(5, ui.COLOR_PRIMARIO),
                                                     left=ft.BorderSide(1, ui.COLOR_BORDE),
                                                     right=ft.BorderSide(1, ui.COLOR_BORDE),
                                                     bottom=ft.BorderSide(1, ui.COLOR_BORDE)),
                                    shadow=ft.BoxShadow(blur_radius=24, offset=ft.Offset(0, 6),
                                                        color="#1F0F2A3A"))
        # Créditos del equipo debajo de la tarjeta (ver ui.creditos_equipo).
        self.creditos = ft.Container(content=ui.creditos_equipo())
        # La fila de ancho completo centra la tarjeta en tablet y escritorio.
        # La columna exterior centra verticalmente y permite desplazarse
        # (scroll) si la pantalla del celular es muy baja.
        self.control = ft.Container(
            content=ft.Column(
                [ft.Row([ft.Column([self.tarjeta, self.creditos],
                                   horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20,
                                   tight=True)],
                        alignment=ft.MainAxisAlignment.CENTER)],
                alignment=ft.MainAxisAlignment.CENTER, expand=True, scroll=ft.ScrollMode.AUTO,
            ),
            expand=True, padding=ft.Padding.all(16), bgcolor=ui.COLOR_FONDO,
            alignment=ft.Alignment.CENTER,
        )
        self.ajustar()

    def ajustar(self) -> None:
        """Celular: tarjeta a todo el ancho (menos el margen). Tablet/escritorio: 420 px."""
        # Se llama al crear la pantalla y cada vez que cambia el tamaño de la
        # ventana (desde src/main.py). Los 32 px son el margen de 16 px a cada lado.
        ancho = (self.page.width or 390) - 32 if ui.es_movil(self.page) else 420
        self.tarjeta.width = ancho
        self.creditos.width = ancho

    def _ingresar(self) -> None:
        # Paso 1: limpiar el mensaje anterior, bloquear el botón (evita doble
        # clic) y mostrar el círculo de carga.
        self.mensaje.value = ""
        self.boton.disabled = True
        self.cargando.visible = True
        self.page.update()
        try:
            # Paso 2: el servicio valida y consulta a Supabase.
            usuario = iniciar_sesion(self.correo.value, self.contrasena.value)
        except (ErrorAutenticacion, RuntimeError) as e:
            # Paso 3a (HU01 criterio 2): error → se muestra el motivo, se borra
            # la contraseña y se vuelve a habilitar el botón.
            self.mensaje.value = str(e)
            self.contrasena.value = ""
            self.boton.disabled = False
            self.cargando.visible = False
            self.page.update()
            return
        # Paso 3b (HU01 criterio 1): correcto → src/main.py muestra el menú del rol.
        self.al_ingresar(usuario)
