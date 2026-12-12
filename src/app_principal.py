# ============================================================
# 📁 RUTA : src/app_principal.py
# 📌 ARCHIVO: app_principal.py
# 📝 RESUMEN: Pantalla principal después del inicio de sesión (RF01, HU01)
#             con diseño adaptable. Muestra SOLO los módulos del rol:
#               · Celular   (< 600 px): barra superior + menú inferior.
#               · Tablet    (600–1023): menú lateral compacto con íconos.
#               · Escritorio (≥ 1024):  menú lateral extendido con textos.
#             Al cambiar el tamaño de la ventana se reacomoda sola.
#             Lleva el logo de MingaAgua (completo o solo la gota) y el
#             botón «Acerca de» con el equipo de desarrollo.
#             VERSIÓN DEL SPRINT 2: el menú ya muestra los módulos de cada
#             rol, pero las pantallas que se programan en los sprints 3 y 4
#             (el curso tiene 4 sprints) aparecen como «Planificado para el Sprint N», con sus
#             historias de usuario. Así el incremento funciona completo
#             (ingreso → menú por rol → cerrar sesión) sin adelantar trabajo.
#             VERSIÓN DEL SPRINT 3 (29/11/2026): Socios (HU02 y HU03) y
#             Lecturas (HU04) ya son pantallas reales (VistaSocios y
#             VistaLecturas). Cobros, Tarifa y Reportes siguen como
#             «Planificado para el Sprint 4».
#             VERSIÓN DEL SPRINT 4 (13/12/2026): Cobros (HU06), Tarifa (HU05)
#             y Reportes en PDF (HU07) ya son pantallas reales (VistaCobros,
#             VistaTarifas y VistaReportes). Todos los campos tienen filtros
#             de entrada (ver FILTROS en src/utils/ui.py). Se conserva
#             VistaPlanificada para futuros módulos.
#             (Sprint 4, CC-06) Diseño del menú lateral mejorado: tarjeta
#             del usuario con sus iniciales, nombre y rol, y botones
#             «Acerca de» y «Salir» con texto.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿QUÉ MÓDULOS VE CADA ROL? (definido en src/sesion.py → PERMISOS)
#   Administrador → Socios, Lecturas, Cobros, Tarifa, Reportes
#   Tesorero      → Cobros, Reportes
#   Lector        → Lecturas
#
# CÓMO SE VE SEGÚN LA PANTALLA:
#
#   CELULAR                     TABLET                  ESCRITORIO
#   ┌──────────────────┐        ┌──┬──────────────┐     ┌────────┬────────────┐
#   │ [logo]     ⓘ  ⇥ │        │💧│              │     │ [logo] │            │
#   ├──────────────────┤        │👥│  pantalla    │     │👥 Socios│  pantalla  │
#   │                  │        │📏│  del módulo  │     │📏 Lect. │  del módulo│
#   │ pantalla del     │        │💵│              │     │💵 Cobros│            │
#   │ módulo           │        │  │              │     │ Pablo   │            │
#   ├──────────────────┤        │ⓘ │              │     │ ⓘ  ⇥    │            │
#   │ 👥  📏  💵  ⚙  📄 │        │⇥ │              │     │         │            │
#   └──────────────────┘        └──┴──────────────┘     └────────┴────────────┘
#
# Cada pantalla de módulo (en este sprint, VistaPlanificada) tiene:
#   .control     → lo que se dibuja
#   .redibujar() → vuelve a dibujar sus listas al cambiar el tamaño
# ============================================================

import flet as ft

from src import config, sesion
from src.cobros.vista_cobros import VistaCobros
from src.cobros.vista_tarifas import VistaTarifas
from src.lecturas.vista_lecturas import VistaLecturas
from src.reportes.vista_reportes import VistaReportes
from src.socios.vista_socios import VistaSocios
from src.utils import ui


class VistaPlanificada:
    """Pantalla provisional de un módulo que aún no se programa.

    Muestra en qué sprint se desarrolla y qué historias de usuario cubre,
    tal como está en el Product Backlog de Jira. Cuando llegue su sprint,
    esta clase se reemplaza en la lista MODULOS por la pantalla real
    (por ejemplo VistaSocios) y no hay que tocar nada más.
    """

    def __init__(self, page: ft.Page, titulo: str, sprint: str, historias: str, descripcion: str):
        self.page = page
        self.control = ft.Column([
            ui.titulo(titulo),
            ui.tarjeta(
                ft.Icon(ft.Icons.CONSTRUCTION, color=ui.COLOR_PRIMARIO, size=40),
                ui.texto(f"Planificado para el {sprint}", ui.TAM_NORMAL, negrita=True),
                ui.texto(descripcion),
                ui.texto(f"Historias de usuario: {historias}", ui.TAM_PEQUENO, color=ui.COLOR_SECUNDARIO),
            ),
        ], spacing=16, scroll=ft.ScrollMode.AUTO, expand=True)

    def redibujar(self) -> None:
        # No tiene listas que cambien con el tamaño de la pantalla.
        pass


def planificado(titulo: str, sprint: str, historias: str, descripcion: str):
    # Devuelve una "clase" que app_principal puede crear con clase(page),
    # igual que las pantallas reales.
    return lambda page: VistaPlanificada(page, titulo, sprint, historias, descripcion)


# (permiso, texto corto, ícono, ícono seleccionado, clase de la pantalla)
# Para agregar un módulo nuevo basta con añadir una línea aquí y su
# permiso en src/sesion.py.
MODULOS = [
    # Sprint 3: pantallas reales de HU02 y HU03 (Socios y medidores) y HU04 (Lecturas).
    ("socios", "Socios", ft.Icons.PEOPLE_OUTLINE, ft.Icons.PEOPLE, VistaSocios),
    ("lecturas", "Lecturas", ft.Icons.SPEED_OUTLINED, ft.Icons.SPEED, VistaLecturas),
    # Sprint 4: pantallas reales de HU06 (Cobros), HU05 (Tarifa) y HU07 (Reportes en PDF).
    ("cobros", "Cobros", ft.Icons.PAYMENTS_OUTLINED, ft.Icons.PAYMENTS, VistaCobros),
    ("tarifas", "Tarifa", ft.Icons.TUNE_OUTLINED, ft.Icons.TUNE, VistaTarifas),
    ("reportes", "Reportes", ft.Icons.DESCRIPTION_OUTLINED, ft.Icons.DESCRIPTION, VistaReportes),
]

# Nombre legible de cada rol para mostrarlo en el menú.
NOMBRE_ROL = {"administrador": "Administrador", "tesorero": "Tesorero", "lector": "Lector de medidores"}


class PantallaPrincipal:
    def __init__(self, page: ft.Page, usuario: sesion.Usuario, al_salir):
        self.page = page
        self.usuario = usuario
        self.al_salir = al_salir          # función de src/main.py para volver al ingreso
        # Filtra la lista de módulos: solo los que el rol puede usar.
        self.modulos = [m for m in MODULOS if usuario.puede(m[0])]
        self.indice = 0                   # módulo abierto (0 = el primero de su lista)
        self.vista = None                 # pantalla del módulo abierto
        self.tipo = ui.tipo_pantalla(page.width)   # "movil", "tablet" o "escritorio"
        self.control = ft.Container(expand=True, bgcolor=ui.COLOR_FONDO)
        self._crear_vista()
        self.construir()

    # ------------------------------------------------------------------
    def _crear_vista(self) -> None:
        # Crea la pantalla del módulo seleccionado (ej.: VistaCobros(page)).
        if not self.modulos:
            self.vista = None
            return
        clase = self.modulos[self.indice][4]   # posición 4 de la tupla = la clase
        self.vista = clase(self.page)

    def _cuerpo(self) -> ft.Control:
        # Área central donde va la pantalla del módulo, con margen interior
        # más pequeño en el celular (12 px) que en pantallas grandes (24 px).
        if self.vista is None:
            return ft.Container(content=ui.texto("Su rol no tiene módulos asignados."), padding=ft.Padding.all(24))
        relleno = 12 if self.tipo == "movil" else 24
        return ft.Container(content=self.vista.control, expand=True, padding=ft.Padding.all(relleno))

    def construir(self) -> None:
        """Arma la distribución según el tamaño actual de la pantalla."""
        self.tipo = ui.tipo_pantalla(self.page.width)
        if self.vista is not None:
            self.vista.redibujar()     # la lista del módulo pasa a tabla o tarjetas

        if self.tipo == "movil":
            # ---- CELULAR: barra superior con logo + menú inferior ----
            self.page.appbar = ft.AppBar(
                title=ui.logo(170),
                bgcolor=ft.Colors.WHITE,
                actions=[ft.IconButton(icon=ft.Icons.INFO_OUTLINE, icon_color=ui.COLOR_PRIMARIO,
                                       tooltip="Acerca de MingaAgua",
                                       on_click=lambda _e: ui.mostrar_acerca_de(self.page)),
                         ft.IconButton(icon=ft.Icons.LOGOUT, icon_color=ui.COLOR_PRIMARIO,
                                       tooltip="Cerrar sesión", on_click=lambda _e: self._salir())],
            )
            # El menú inferior solo tiene sentido con dos o más módulos (el lector tiene uno).
            self.page.navigation_bar = ft.NavigationBar(
                destinations=[ft.NavigationBarDestination(icon=m[2], selected_icon=m[3], label=m[1])
                              for m in self.modulos],
                selected_index=self.indice, on_change=self._cambiar_modulo,
            ) if len(self.modulos) > 1 else None
            self.control.content = self._cuerpo()
        else:
            # ---- TABLET / ESCRITORIO: menú lateral (NavigationRail) ----
            self.page.appbar = None
            self.page.navigation_bar = None
            extendido = self.tipo == "escritorio"   # True = muestra los textos al lado del ícono
            menu = ft.NavigationRail(
                selected_index=self.indice, extended=extendido, min_width=88,
                label_type=None if extendido else ft.NavigationRailLabelType.ALL,
                bgcolor=ft.Colors.WHITE,
                # Escritorio: logo completo. Tablet: solo la gota (el menú es angosto).
                leading=ft.Container(
                    content=ui.logo(190) if extendido else ui.logo_gota(44),
                    padding=ft.Padding.only(top=12, bottom=12),
                ),
                destinations=[ft.NavigationRailDestination(icon=m[2], selected_icon=m[3], label=m[1])
                              for m in self.modulos],
                # Parte de abajo del menú: usuario y rol (solo en escritorio),
                # botón «Acerca de» y botón para cerrar sesión.
                # (Sprint 4, CC-06) Tarjeta del usuario: iniciales en un círculo,
                # nombre y rol (escritorio), y botones con texto para que se
                # entienda qué hace cada uno. En tablet solo se ven los íconos.
                trailing=self._bloque_usuario(extendido),
                on_change=self._cambiar_modulo,
            )
            # Menú | línea divisoria | pantalla del módulo.
            self.control.content = ft.Row(
                [menu, ft.VerticalDivider(width=1), self._cuerpo()], expand=True, spacing=0,
            )

    def _bloque_usuario(self, extendido: bool) -> ft.Control:
        # (Sprint 4, CC-06) Parte de abajo del menú lateral.
        # Iniciales del usuario: "Pablo Quichimbo" → "PQ".
        iniciales = "".join(p[0] for p in (self.usuario.nombres or "?").split()[:2]).upper()
        avatar = ft.CircleAvatar(content=ft.Text(iniciales, size=ui.TAM_PEQUENO, weight=ft.FontWeight.BOLD,
                                                 color=ui.COLOR_PRIMARIO),
                                 bgcolor=ui.COLOR_PRIMARIO_CLARO, radius=18)
        acerca = lambda _e: ui.mostrar_acerca_de(self.page)   # noqa: E731
        if not extendido:
            # Tablet: menú angosto, solo íconos.
            return ft.Column([
                avatar,
                ft.IconButton(icon=ft.Icons.INFO_OUTLINE, icon_color=ui.COLOR_PRIMARIO,
                              tooltip="Acerca de MingaAgua", on_click=acerca),
                ft.IconButton(icon=ft.Icons.LOGOUT, icon_color=ui.COLOR_ERROR,
                              tooltip="Cerrar sesión", on_click=lambda _e: self._salir()),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4)
        # Escritorio: tarjeta con nombre y rol, y dos botones con texto.
        return ft.Container(
            content=ft.Column([
                ft.Row([avatar, ft.Column([
                    ui.texto(self.usuario.nombres, ui.TAM_PEQUENO, negrita=True),
                    ui.texto(NOMBRE_ROL.get(self.usuario.rol, self.usuario.rol), ui.TAM_PEQUENO,
                             color=ui.COLOR_SECUNDARIO),
                ], spacing=0, tight=True)], spacing=10),
                ft.Row([
                    ft.TextButton(content="Acerca de", icon=ft.Icons.INFO_OUTLINE, on_click=acerca),
                    ft.TextButton(content="Salir", icon=ft.Icons.LOGOUT,
                                  style=ft.ButtonStyle(color=ui.COLOR_ERROR),
                                  on_click=lambda _e: self._salir()),
                ], spacing=0),
            ], spacing=6, tight=True),
            width=200, padding=ft.Padding.all(10), margin=ft.Margin.only(top=16),
            bgcolor=ui.COLOR_FONDO, border_radius=ft.BorderRadius.all(12),
            border=ft.Border.all(1, ui.COLOR_BORDE),
        )

    def ajustar(self) -> None:
        """Se llama cuando cambia el tamaño de la ventana o se gira la tablet/celular."""
        # Solo se reconstruye si cambió de categoría (por ejemplo, de tablet a
        # escritorio); así no se redibuja en cada píxel que se mueve la ventana.
        if ui.tipo_pantalla(self.page.width) != self.tipo:
            self.construir()
            self.page.update()

    # ------------------------------------------------------------------
    def _cambiar_modulo(self, e) -> None:
        # Se ejecuta al tocar un ícono del menú: e.control es el menú y
        # selected_index la posición del módulo elegido.
        self.indice = int(e.control.selected_index)
        self._crear_vista()
        self.construir()
        self.page.update()

    def _salir(self) -> None:
        ui.confirmar(self.page, "¿Desea cerrar la sesión?", self.al_salir)
