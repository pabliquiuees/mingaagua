# ============================================================
# 📁 RUTA : src/main.py
# 📌 ARCHIVO: main.py
# 📝 RESUMEN: Punto de entrada de MingaAgua (Flet). Configura el registro
#             de errores, verifica el archivo .env y alterna entre la
#             pantalla de inicio de sesión y la principal. El mismo código
#             corre en escritorio (Windows/macOS/Linux), tablet y celular.
# CÓMO SE EJECUTA: desde la carpeta raíz con  python main.py
#   (ver main.py de la raíz para celular, tablet e instaladores).
#             (Sprint 4, CC-06) Aplica el tema visual general ui.tema().
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# FLUJO DE LA APLICACIÓN (lo que pasa al abrirla):
#
#   main.py (raíz) ──► main(page)            ← este archivo
#                         │ 1. configura logs, colores y tamaño mínimo
#                         │ 2. revisa que el .env esté completo
#                         ▼
#                    Aplicacion(page)
#                         │ 3. muestra PantallaLogin
#                         ▼
#      usuario y contraseña correctos ──► mostrar_principal(usuario)
#                         │ 4. muestra PantallaPrincipal con el menú de su rol
#                         ▼
#      "Cerrar sesión" ──► salir() ──► vuelve a PantallaLogin
#
# "page" es la ventana (o la pantalla del celular). Flet la crea y se la
# entrega a la función main(); todo lo que se agrega a page se dibuja.
# ============================================================

import logging

import flet as ft

from src import config
from src.app_principal import PantallaPrincipal
from src.login import servicio_auth
from src.login.ventana_login import PantallaLogin
from src.utils import ui

log = logging.getLogger("mingaagua")


class Aplicacion:
    """Controla qué pantalla se muestra: el ingreso o la principal."""

    def __init__(self, page: ft.Page):
        self.page = page
        self.pantalla = None   # pantalla que se está mostrando ahora
        # Cuando cambia el tamaño de la ventana (o se gira el celular) se
        # llama a _ajustar para reacomodar la pantalla.
        page.on_resize = lambda _e: self._ajustar()
        # Al cerrar la ventana se cierra la sesión en Supabase.
        page.on_close = lambda _e: servicio_auth.cerrar_sesion()
        self.mostrar_login()

    def _mostrar(self, pantalla) -> None:
        # Reemplaza todo el contenido de la ventana por la nueva pantalla.
        # Cada pantalla tiene un atributo .control con lo que se dibuja.
        self.pantalla = pantalla
        self.page.controls.clear()
        self.page.add(pantalla.control)
        self.page.update()   # en Flet, nada cambia en pantalla hasta llamar update()

    def mostrar_login(self) -> None:
        # Quita la barra superior y el menú inferior del celular (si los había).
        self.page.appbar = None
        self.page.navigation_bar = None
        # Se le pasa a PantallaLogin la función que debe llamar cuando el
        # ingreso sea correcto (patrón "callback").
        self._mostrar(PantallaLogin(self.page, al_ingresar=self.mostrar_principal))

    def mostrar_principal(self, usuario) -> None:
        # Queda registrado en el log quién ingresó y con qué rol.
        log.info("Ingreso: %s (%s)", usuario.correo, usuario.rol)
        self._mostrar(PantallaPrincipal(self.page, usuario, al_salir=self.salir))

    def salir(self) -> None:
        servicio_auth.cerrar_sesion()
        self.mostrar_login()

    def _ajustar(self) -> None:
        try:
            self.pantalla.ajustar()
            self.page.update()
        except Exception:  # noqa: BLE001 — un error de dibujo nunca debe cerrar la app
            log.exception("Error al reacomodar la pantalla")


def main(page: ft.Page) -> None:
    # 1. Configuración general de la ventana.
    config.configurar_logs()
    page.title = f"{config.APP_NOMBRE} · {config.NOMBRE_JUNTA}"   # título de la ventana
    page.theme_mode = ft.ThemeMode.LIGHT                           # siempre modo claro
    # (Sprint 4, CC-06) Tema general: paleta a partir del verde del logo y estilo
    # uniforme de botones, menú y diálogos (ver ui.tema()). Antes era solo
    # ft.Theme(color_scheme_seed=ui.COLOR_PRIMARIO).
    page.theme = ui.tema()
    page.bgcolor = ui.COLOR_FONDO
    page.padding = 0
    # En escritorio existe page.window: se fija un tamaño mínimo para que la
    # ventana no se achique tanto que se rompa el diseño. En el celular es None.
    if page.window is not None:
        page.window.min_width = 360
        page.window.min_height = 600

    # 2. Si falta la configuración de Supabase, se muestra qué falta y se detiene.
    problemas = config.verificar_configuracion()
    if problemas:
        page.add(ft.Container(
            content=ft.Column([
                ui.titulo("No se puede iniciar MingaAgua"),
                *[ui.texto("• " + p) for p in problemas],
                ui.texto("Copie .env.example como .env y complete los datos de Supabase."),
            ], spacing=8),
            padding=ft.Padding.all(24),
        ))
        return

    # 3. Todo en orden: arranca la aplicación con la pantalla de ingreso.
    Aplicacion(page)


# Este bloque solo se ejecuta si se corre este archivo directamente
# (python -m src.main). Lo normal es usar main.py de la raíz.
if __name__ == "__main__":
    ft.run(main)
