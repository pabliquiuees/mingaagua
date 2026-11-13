# ============================================================
# 📁 RUTA : src/utils/ui.py
# 📌 ARCHIVO: ui.py
# 📝 RESUMEN: Componentes visuales reutilizables con Flet (RNF03).
#             Define los tamaños de pantalla (celular, tablet, escritorio),
#             campos y botones uniformes, avisos, confirmaciones y una
#             tabla adaptable: tabla clásica en tablet/escritorio y
#             tarjetas en el celular. Incluye los créditos del equipo
#             y el diálogo «Acerca de».
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿QUÉ ES FLET?
# Flet es una librería de Python para hacer interfaces gráficas. Por dentro
# usa Flutter (de Google), por eso el MISMO código corre en Windows, macOS,
# Linux, Android e iPhone. Cada elemento de la pantalla es un "control":
# ft.Text (texto), ft.TextField (caja de texto), ft.FilledButton (botón),
# ft.Column (uno debajo de otro), ft.Row (uno al lado de otro), etc.
#
# ¿POR QUÉ ESTE ARCHIVO?
# Para que TODAS las pantallas se vean iguales (mismos colores, tamaños de
# letra, botones y mensajes) sin repetir código. Si mañana se cambia el
# color principal, se cambia solo aquí y se actualiza toda la aplicación.
#
# ¿CÓMO SE ADAPTA A CELULAR, TABLET Y ESCRITORIO?
# 1. tipo_pantalla() clasifica el ancho de la ventana en tres tamaños.
# 2. Los campos usan ResponsiveRow, una cuadrícula de 12 columnas: con
#    col={"xs": 12, "sm": 6, "lg": 4} el campo ocupa 12/12 en celular
#    (1 por fila), 6/12 en tablet (2 por fila) y 4/12 en escritorio (3 por fila).
# 3. tabla_adaptable() dibuja una tabla en pantallas grandes y tarjetas en
#    el celular.
# ============================================================

import os            # abrir archivos en Windows
import subprocess    # abrir archivos en macOS y Linux
import sys           # saber en qué sistema operativo estamos
from datetime import date
from pathlib import Path

import flet as ft    # librería de interfaz gráfica

# --------------------------- Diseño uniforme ---------------------------
# Colores tomados del logo de MingaAgua: verde agua (gota y "Agua") y azul noche ("Minga").
COLOR_PRIMARIO = "#02675D"        # botones, menú seleccionado, títulos de tabla
COLOR_PRIMARIO_CLARO = "#E0F2EF"  # fondo de encabezados y fila seleccionada
COLOR_TEXTO = "#011F34"           # texto normal (azul noche, muy legible)
COLOR_SECUNDARIO = "#475569"      # textos de ayuda
COLOR_ERROR = "#B71C1C"           # avisos de error (rojo)
COLOR_EXITO = "#2E7D32"           # avisos de éxito (verde)
COLOR_FONDO = "#F5F7FA"           # fondo general de la aplicación

# Imágenes en la carpeta assets/ de la raíz del proyecto
LOGO = "logo.png"            # logo completo: gota + "MingaAgua"
LOGO_GOTA = "logo_gota.png"  # solo la gota, para espacios pequeños


def logo(ancho: int = 220) -> ft.Image:
    # Devuelve el logo completo con el ancho pedido; CONTAIN mantiene la proporción.
    return ft.Image(src=LOGO, width=ancho, fit=ft.BoxFit.CONTAIN, semantics_label="MingaAgua")


def logo_gota(alto: int = 40) -> ft.Image:
    # Solo la gota: se usa en el menú angosto de la tablet.
    return ft.Image(src=LOGO_GOTA, height=alto, width=alto, fit=ft.BoxFit.CONTAIN,
                    semantics_label="MingaAgua")

# Solo tres tamaños de letra en toda la aplicación (diseño uniforme).
TAM_TITULO = 20
TAM_NORMAL = 14
TAM_PEQUENO = 12

ALTO_BOTON = 44

# ------------------------ Tamaños de pantalla ------------------------
ANCHO_TABLET = 600       # menos de 600 px  → celular
ANCHO_ESCRITORIO = 1024  # 600 a 1023 px    → tablet; 1024 px o más → escritorio


def tipo_pantalla(ancho: float | None) -> str:
    # Si todavía no se conoce el ancho (None), se asume escritorio.
    ancho = ancho or ANCHO_ESCRITORIO
    if ancho < ANCHO_TABLET:
        return "movil"
    if ancho < ANCHO_ESCRITORIO:
        return "tablet"
    return "escritorio"


def es_movil(page: ft.Page) -> bool:
    # page.width es el ancho actual de la ventana o de la pantalla del celular.
    return tipo_pantalla(page.width) == "movil"


# Ancho de cada campo en la cuadrícula de 12 columnas (ResponsiveRow):
# celular = 1 campo por fila, tablet = 2 por fila, escritorio = 3 por fila.
# xs = celular, sm = tablet, lg = escritorio.
COL_CAMPO = {"xs": 12, "sm": 6, "lg": 4}
# Para campos largos (por ejemplo, la lista de medidores): ancho completo,
# salvo en escritorio, donde ocupa 8 de 12 columnas.
COL_ANCHO = {"xs": 12, "sm": 12, "lg": 8}


def periodo_actual() -> str:
    # Mes actual con formato AAAA-MM; {hoy.month:02d} agrega el 0: 3 → "03".
    hoy = date.today()
    return f"{hoy.year}-{hoy.month:02d}"


def numero(valor) -> str:
    """Formato 1,234.56 (punto decimal y coma de miles)."""
    try:
        # ":,.2f" = separador de miles con coma y 2 decimales con punto.
        return f"{float(valor):,.2f}"
    except (TypeError, ValueError):
        # Si no es un número (texto, None…), se muestra tal cual.
        return str(valor or "")


# ----------------------------- Controles -----------------------------
# "Fábricas" de controles: cada pantalla llama a estas funciones en lugar de
# crear los controles a mano, así todos quedan con el mismo estilo.

def titulo(texto: str) -> ft.Text:
    # Título grande de cada pantalla.
    return ft.Text(texto, size=TAM_TITULO, weight=ft.FontWeight.BOLD, color=COLOR_TEXTO)


def texto(valor: str, tam: int = TAM_NORMAL, negrita: bool = False,
          color: str = COLOR_TEXTO) -> ft.Text:
    # Texto normal; se puede pedir más pequeño, en negrita o de otro color.
    return ft.Text(valor, size=tam, color=color,
                   weight=ft.FontWeight.BOLD if negrita else ft.FontWeight.NORMAL)


def campo(etiqueta: str, valor: str = "", ayuda: str = "", numerico: bool = False,
          clave: bool = False, col: dict | None = None, al_enter=None) -> ft.TextField:
    # Caja de texto estándar.
    #   etiqueta → texto que describe el campo ("Cédula *")
    #   ayuda    → ejemplo gris dentro del campo vacío ("09XXXXXXXX")
    #   numerico → en el celular abre el teclado numérico
    #   clave    → oculta lo que se escribe (contraseña) y muestra el ojito
    #   col      → cuánto ocupa en la cuadrícula (por defecto COL_CAMPO)
    #   al_enter → función que se ejecuta al presionar Enter
    return ft.TextField(
        label=etiqueta, value=valor, hint_text=ayuda or None, dense=True,
        col=col or COL_CAMPO,
        password=clave, can_reveal_password=clave,
        keyboard_type=ft.KeyboardType.NUMBER if numerico else ft.KeyboardType.TEXT,
        on_submit=al_enter,
    )


def lista(etiqueta: str, opciones: list[tuple[str, str]], al_cambiar=None,
          col: dict | None = None, filtro: bool = False) -> ft.Dropdown:
    """opciones = [(clave, texto visible), ...]"""
    # Lista desplegable. "clave" es el valor interno (por ejemplo, el id del
    # medidor) y "texto" lo que ve el usuario. Con filtro=True se puede
    # escribir para buscar dentro de la lista.
    return ft.Dropdown(
        label=etiqueta, dense=True, col=col or COL_CAMPO, expand=True,
        options=[ft.DropdownOption(key=k, text=t) for k, t in opciones],
        enable_filter=filtro, editable=filtro, on_select=al_cambiar,
    )


def boton(texto_boton: str, al_pulsar, icono=None, color: str = COLOR_PRIMARIO,
          col: dict | None = None) -> ft.FilledButton:
    # Botón estándar. Por defecto ocupa todo el ancho en celular, la mitad en
    # tablet pequeña, un tercio en tablet grande y un cuarto en escritorio.
    return ft.FilledButton(content=texto_boton, icon=icono, on_click=al_pulsar,
                           bgcolor=color, col=col or {"xs": 12, "sm": 6, "md": 4, "lg": 3})


def tarjeta(*controles, padding: int = 16) -> ft.Container:
    # Caja blanca con esquinas redondeadas que agrupa controles relacionados
    # (por ejemplo, el formulario del socio). *controles recibe cualquier
    # cantidad de controles y los apila en una columna.
    return ft.Container(
        content=ft.Column(list(controles), spacing=12),
        padding=ft.Padding.all(padding), bgcolor=ft.Colors.WHITE,
        border_radius=ft.BorderRadius.all(12),
    )


# ------------------------- Créditos del equipo -------------------------
def creditos_equipo() -> ft.Column:
    """Pie de la pantalla de ingreso: equipo de desarrollo, asignatura y universidad."""
    # Se importa aquí adentro para que ui.py no dependa de config al cargarse.
    from src import config
    return ft.Column(
        [
            texto("Equipo de desarrollo", TAM_PEQUENO, negrita=True, color=COLOR_TEXTO),
            # Un texto por integrante; al Scrum Master se le agrega su rol.
            # El * "desempaqueta" la lista dentro de la lista de controles.
            *[ft.Text(nombre + ("  ·  Scrum Master" if "Scrum Master" in rol else ""),
                      size=TAM_PEQUENO, color=COLOR_SECUNDARIO, text_align=ft.TextAlign.CENTER)
              for nombre, rol in config.EQUIPO],
            ft.Text(f"{config.ASIGNATURA}  ·  {config.UNIVERSIDAD}", size=TAM_PEQUENO,
                    color=COLOR_SECUNDARIO, text_align=ft.TextAlign.CENTER),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2,
    )


def mostrar_acerca_de(page: ft.Page) -> None:
    """Diálogo «Acerca de MingaAgua» con el equipo, la asignatura y la docente."""
    from src import config
    # Una fila por integrante: ícono de persona + nombre en negrita + rol debajo.
    filas = [ft.Row([ft.Icon(ft.Icons.PERSON, color=COLOR_PRIMARIO, size=18),
                     ft.Column([texto(nombre, TAM_PEQUENO, negrita=True),
                                texto(rol, TAM_PEQUENO, color=COLOR_SECUNDARIO)], spacing=0)],
                    spacing=8)
             for nombre, rol in config.EQUIPO]
    # show_dialog abre una ventana emergente encima de la pantalla actual.
    page.show_dialog(ft.AlertDialog(
        title=logo(220),
        content=ft.Column(
            [
                texto(f"Versión {config.APP_VERSION}", TAM_PEQUENO, color=COLOR_SECUNDARIO),
                texto("Equipo de desarrollo", negrita=True),
                *filas,
                ft.Divider(),
                texto(config.UNIVERSIDAD, TAM_PEQUENO),
                texto(config.ASIGNATURA, TAM_PEQUENO),
                texto(f"Docente: {config.DOCENTE}", TAM_PEQUENO),
            ],
            spacing=8, tight=True, scroll=ft.ScrollMode.AUTO,
        ),
        # pop_dialog cierra la ventana emergente.
        actions=[ft.FilledButton(content="Cerrar", bgcolor=COLOR_PRIMARIO,
                                 on_click=lambda _e: page.pop_dialog())],
    ))


# ------------------------------ Mensajes ------------------------------
def aviso(page: ft.Page, mensaje: str, error: bool = False) -> None:
    # Barra que aparece unos segundos en la parte de abajo (SnackBar):
    # verde si salió bien, roja si hubo un error.
    page.show_dialog(ft.SnackBar(
        content=ft.Text(mensaje, color=ft.Colors.WHITE, size=TAM_NORMAL),
        bgcolor=COLOR_ERROR if error else COLOR_EXITO,
    ))


def error(page: ft.Page, mensaje: str) -> None:
    # Atajo para mostrar un aviso rojo.
    aviso(page, mensaje, error=True)


def confirmar(page: ft.Page, pregunta: str, al_aceptar) -> None:
    """Diálogo Sí/No. Solo para acciones importantes (cobrar, desactivar, cambiar tarifa)."""
    # "al_aceptar" es una función que se ejecuta SOLO si el usuario pulsa "Sí".
    # Así cada pantalla decide qué hacer sin repetir el código del diálogo.
    def cerrar(_e=None):
        page.pop_dialog()

    def aceptar(_e):
        page.pop_dialog()   # primero se cierra el diálogo
        al_aceptar()        # luego se ejecuta la acción confirmada

    page.show_dialog(ft.AlertDialog(
        modal=True,   # no se cierra tocando afuera: hay que elegir Sí o No
        title=ft.Text("Confirmar", size=TAM_TITULO, weight=ft.FontWeight.BOLD),
        content=ft.Text(pregunta, size=TAM_NORMAL, color=COLOR_TEXTO),
        actions=[ft.TextButton(content="No", on_click=cerrar),
                 ft.FilledButton(content="Sí", on_click=aceptar, bgcolor=COLOR_PRIMARIO)],
    ))


# --------------------------- Tabla adaptable ---------------------------
def tabla_adaptable(page: ft.Page, columnas: list[tuple[str, str]], filas: list[dict],
                    al_seleccionar=None, seleccionado=None, clave_id: str = "id",
                    titulo_tarjeta: str | None = None, vacio: str = "No hay registros.") -> ft.Control:
    """
    columnas = [(clave, encabezado), ...]
    Escritorio/tablet → DataTable con desplazamiento horizontal.
    Celular           → una tarjeta por fila (no hay que mover la pantalla de lado).
    """
    # Parámetros:
    #   filas          → lista de diccionarios (cada uno es un registro)
    #   al_seleccionar → función que se llama al tocar una fila (o None)
    #   seleccionado   → id de la fila elegida, para resaltarla
    #   titulo_tarjeta → columna que va en negrita como título de cada tarjeta
    #   vacio          → mensaje cuando no hay registros
    if not filas:
        return ft.Container(content=texto(vacio, color=COLOR_SECUNDARIO), padding=ft.Padding.all(12))

    def valor(fila, clave):
        # Los decimales se muestran con formato 1,234.56; None se muestra vacío.
        v = fila.get(clave)
        return numero(v) if isinstance(v, float) else ("" if v is None else str(v))

    # ---- CELULAR: una tarjeta por registro ----
    if es_movil(page):
        principal = titulo_tarjeta or columnas[0][0]
        tarjetas = []
        for fila in filas:
            elegido = seleccionado is not None and fila.get(clave_id) == seleccionado
            # Cada dato (menos el título) va como "Encabezado: valor".
            detalle = [ft.Row([texto(enc + ":", TAM_PEQUENO, color=COLOR_SECUNDARIO),
                               texto(valor(fila, cl), TAM_PEQUENO)], spacing=6, wrap=True)
                       for cl, enc in columnas if cl != principal]
            tarjetas.append(ft.Container(
                content=ft.Column([texto(valor(fila, principal), negrita=True), *detalle], spacing=2),
                padding=ft.Padding.all(12), border_radius=ft.BorderRadius.all(10),
                bgcolor=COLOR_PRIMARIO_CLARO if elegido else ft.Colors.WHITE,
                # "f=fila" congela la fila de esta vuelta del for; sin eso, todas
                # las tarjetas apuntarían a la última fila.
                on_click=(lambda _e, f=fila: al_seleccionar(f)) if al_seleccionar else None,
            ))
        # STRETCH hace que cada tarjeta ocupe todo el ancho de la pantalla.
        return ft.Column(tarjetas, spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    # ---- TABLET / ESCRITORIO: tabla clásica ----
    tabla = ft.DataTable(
        columns=[ft.DataColumn(label=texto(enc, TAM_PEQUENO, negrita=True)) for _, enc in columnas],
        rows=[ft.DataRow(
            cells=[ft.DataCell(content=texto(valor(f, cl), TAM_PEQUENO)) for cl, _ in columnas],
            selected=seleccionado is not None and f.get(clave_id) == seleccionado,
            on_select_change=(lambda _e, fila=f: al_seleccionar(fila)) if al_seleccionar else None,
        ) for f in filas],
        heading_row_color=COLOR_PRIMARIO_CLARO, column_spacing=24, bgcolor=ft.Colors.WHITE,
        border_radius=ft.BorderRadius.all(10),
    )
    # La tabla va dentro de una fila con desplazamiento: si no entra a lo
    # ancho (tablet), se puede mover de lado sin romper la pantalla.
    return ft.Row([tabla], scroll=ft.ScrollMode.AUTO)


# ------------------------------ Archivos ------------------------------
def abrir_archivo(page: ft.Page, ruta: Path) -> None:
    """En escritorio abre el PDF; en celular/tablet informa dónde se guardó."""
    if page.platform in (ft.PagePlatform.ANDROID, ft.PagePlatform.IOS):
        aviso(page, f"Reporte guardado en: {ruta}")
        return
    try:
        # Cada sistema operativo abre archivos con un comando distinto;
        # así se usa el visor de PDF que el usuario ya tiene instalado.
        if sys.platform.startswith("win"):
            os.startfile(ruta)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":          # macOS
            subprocess.Popen(["open", str(ruta)])
        else:                                   # Linux
            subprocess.Popen(["xdg-open", str(ruta)])
        aviso(page, f"Reporte generado: {ruta.name}")
    except OSError:
        # Si no se pudo abrir, al menos se informa dónde quedó guardado.
        aviso(page, f"Reporte guardado en: {ruta}")
