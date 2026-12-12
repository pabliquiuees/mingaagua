# ============================================================
# 📁 RUTA : src/utils/ui.py
# 📌 ARCHIVO: ui.py
# 📝 RESUMEN: Componentes visuales reutilizables con Flet (RNF03).
#             Define los tamaños de pantalla (celular, tablet, escritorio),
#             campos y botones uniformes, avisos, confirmaciones y una
#             tabla adaptable: tabla clásica en tablet/escritorio y
#             tarjetas en el celular. Incluye los créditos del equipo
#             y el diálogo «Acerca de».
#             (Sprint 4) Filtros de entrada por tipo de dato: cada campo
#             solo deja escribir los caracteres permitidos (por ejemplo,
#             la cédula solo números) y limita la cantidad de caracteres.
#             (Sprint 4, cambio CC-06) Mejora del diseño visual: tema
#             general (tema()), encabezados con barra de acento, campos y
#             botones redondeados y uniformes, tarjetas con borde suave,
#             tablas dentro de un marco y estados con etiquetas de color.
#             (Sprint 4, corrección) Filtro de entrada propio en Python
#             (limpiar_entrada): en esta versión de Flet el input_filter no
#             bloquea las teclas, así que cada cambio del campo se limpia en
#             Python. El correo se convierte siempre a minúsculas.
#             (Sprint 4, versión web) abrir_archivo: en el navegador el PDF
#             se publica con un enlace aleatorio (publicar_descarga) y se
#             muestra un botón «Abrir PDF» para verlo o descargarlo.
#             (Sprint 4, app de celular) abrir_archivo: en Android/iPhone se
#             abre el diálogo «Guardar» del teléfono para dejar el PDF en
#             Descargas (o donde elija el usuario) y poder abrirlo.
#             (Sprint 4, corrección del celular) En la app de Android el
#             teclado dejaba «pegada» la primera letra y no se podía borrar:
#             los formateadores de Flutter (input_filter y max_length) chocan
#             con el autocompletado del teclado. En el celular el filtro y el
#             largo máximo los aplica solo limpiar_entrada (Python) y se apaga
#             el autocompletado. En Windows y en la web no cambia nada.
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
import re            # expresiones regulares para los filtros de entrada
import secrets       # (Sprint 4, web) nombres aleatorios para las descargas
import shutil        # (Sprint 4, web) copiar el PDF y borrar descargas viejas
import time          # (Sprint 4, web) saber qué descargas tienen más de una hora
import subprocess    # abrir archivos en macOS y Linux
import sys           # saber en qué sistema operativo estamos
from datetime import date
from pathlib import Path

import logging       # (Sprint 4, celular) registrar si falla el guardado del PDF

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
# (Sprint 4, CC-06) Colores de apoyo del diseño mejorado.
COLOR_BORDE = "#DCE3EA"           # borde suave de tarjetas, campos y tablas
COLOR_ADVERTENCIA = "#9A5B00"     # texto de la etiqueta «Pendiente» (ámbar oscuro)
COLOR_ADVERTENCIA_CLARO = "#FFF4DB"
COLOR_EXITO_CLARO = "#E3F4E8"
COLOR_NEUTRO = "#475569"
COLOR_NEUTRO_CLARO = "#EEF2F6"
RADIO = 10                        # radio de esquinas de campos, botones y tarjetas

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



def tema() -> ft.Theme:
    """(Sprint 4, CC-06) Tema general de la app: se aplica una sola vez en src/main.py
    (page.theme = ui.tema()) y da el mismo estilo a botones, menú, diálogos y avisos."""
    forma = ft.RoundedRectangleBorder(radius=RADIO)
    return ft.Theme(
        color_scheme_seed=COLOR_PRIMARIO,
        # Botones rellenos: mismas esquinas, relleno uniforme y letra seminegrita.
        filled_button_theme=ft.FilledButtonTheme(style=ft.ButtonStyle(
            shape=forma, padding=ft.Padding.symmetric(horizontal=18, vertical=14),
            text_style=ft.TextStyle(size=TAM_NORMAL, weight=ft.FontWeight.W_600))),
        # Menú lateral: marca del módulo elegido en verde claro y texto en verde.
        navigation_rail_theme=ft.NavigationRailTheme(
            indicator_color=COLOR_PRIMARIO_CLARO,
            selected_label_text_style=ft.TextStyle(size=TAM_NORMAL, weight=ft.FontWeight.BOLD,
                                                   color=COLOR_PRIMARIO),
            unselected_label_text_style=ft.TextStyle(size=TAM_NORMAL, color=COLOR_TEXTO)),
        navigation_bar_theme=ft.NavigationBarTheme(indicator_color=COLOR_PRIMARIO_CLARO),
        dialog_theme=ft.DialogTheme(shape=ft.RoundedRectangleBorder(radius=16)),
    )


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

def titulo(texto: str) -> ft.Control:
    # Título grande de cada pantalla.
    # (Sprint 4, CC-06) Encabezado con barra verde de acento a la izquierda +
    # título en negrita. Antes devolvía solo el texto.
    return ft.Row(
        [ft.Container(width=5, height=26, bgcolor=COLOR_PRIMARIO, border_radius=ft.BorderRadius.all(3)),
         ft.Text(texto, size=TAM_TITULO, weight=ft.FontWeight.BOLD, color=COLOR_TEXTO)],
        spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def texto(valor: str, tam: int = TAM_NORMAL, negrita: bool = False,
          color: str = COLOR_TEXTO) -> ft.Text:
    # Texto normal; se puede pedir más pequeño, en negrita o de otro color.
    return ft.Text(valor, size=tam, color=color,
                   weight=ft.FontWeight.BOLD if negrita else ft.FontWeight.NORMAL)


# ------------------------- Filtros de entrada -------------------------
# Cada filtro es una expresión regular que describe UN carácter permitido.
# Flet (por dentro, Flutter) revisa cada tecla y cada texto pegado y descarta
# lo que no coincide: si en la cédula se escribe una letra, simplemente no
# aparece. Esta es la PRIMERA barrera; la segunda son las validaciones de
# src/utils/validaciones.py al guardar, y la tercera, las restricciones de
# la base de datos en Supabase.
# El mapa completo campo por campo está en src/utils/validaciones.py
# (sección «MAPA DE VALIDACIONES»).
LETRAS = "A-Za-zÁÉÍÓÚÜÑáéíóúüñ"
FILTROS = {
    "digitos":  r"[0-9]",                        # cédula, teléfono
    "decimal":  r"[0-9.,]",                      # lecturas y valores en dinero
    "letras":   rf"[{LETRAS}' .\-]",            # nombres y apellidos
    "texto":    rf"[{LETRAS}0-9 .,#/\-]",       # sector, dirección
    "codigo":   r"[A-Za-z0-9\-]",               # número de medidor (MED-0001)
    "periodo":  r"[0-9\-]",                     # período AAAA-MM
    "correo":   r"[A-Za-z0-9@._+\-]",           # correo electrónico (sin espacios)
    "busqueda": rf"[{LETRAS}0-9 \-]",           # buscador por cédula o nombre
}


# (Sprint 4, corrección del celular) True solo cuando la app instalada (.apk)
# corre en Android o iPhone. sys.getandroidapilevel solo existe en el Python
# de Android. Se lee en cada llamada a campo(), así las pruebas pueden simular
# el celular cambiando este valor.
ES_MOVIL_APP = hasattr(sys, "getandroidapilevel") or sys.platform in ("android", "ios")


# Campos cuyo texto se convierte automáticamente: el correo SIEMPRE en
# minúsculas y el número de medidor SIEMPRE en mayúsculas.
MINUSCULAS = {"correo"}
MAYUSCULAS = {"codigo"}


def limpiar_entrada(tipo: str | None, texto: str, max_largo: int | None = None) -> str:
    """(Sprint 4, corrección) Deja solo los caracteres permitidos por el filtro.

    Ejemplos:
      limpiar_entrada("digitos", "17jkl hg#d")   → "17"
      limpiar_entrada("digitos", "09456kkj")     → "09456"
      limpiar_entrada("correo", "Admin @Junta.EC") → "admin@junta.ec"
    Es una función "pura" (sin pantalla), por eso se prueba con pytest en
    tests/test_filtros_entrada.py.
    """
    texto = texto or ""
    if tipo:
        if tipo in MINUSCULAS:
            texto = texto.lower()
        if tipo in MAYUSCULAS:
            texto = texto.upper()
        # Se recorre letra por letra y se conserva solo la que cumple el patrón.
        patron = re.compile(FILTROS[tipo])
        texto = "".join(c for c in texto if patron.fullmatch(c))
    return texto[:max_largo] if max_largo else texto


def _al_cambiar_filtrado(tipo: str, max_largo: int | None):
    # Devuelve la función que Flet llama en CADA tecla o texto pegado
    # (evento on_change). Si el texto tiene caracteres no permitidos, se
    # reemplaza en el momento por la versión limpia: el usuario ve que la
    # letra «no entra».
    def manejador(e) -> None:
        actual = e.control.value or ""
        limpio = limpiar_entrada(tipo, actual, max_largo)
        if limpio != actual:
            e.control.value = limpio
            e.control.update()
    return manejador


def filtro_entrada(tipo: str | None) -> ft.InputFilter | None:
    # Devuelve el filtro de Flet para el tipo pedido (o None si no hay filtro).
    # allow=True significa «solo se permite lo que coincide con el patrón».
    if not tipo:
        return None
    return ft.InputFilter(regex_string=FILTROS[tipo], allow=True, replacement_string="")


def campo(etiqueta: str, valor: str = "", ayuda: str = "", numerico: bool = False,
          clave: bool = False, col: dict | None = None, al_enter=None,
          filtro: str | None = None, max_largo: int | None = None,
          mayusculas: bool = False) -> ft.TextField:
    # Caja de texto estándar.
    #   etiqueta → texto que describe el campo ("Cédula *")
    #   ayuda    → ejemplo gris dentro del campo vacío ("09XXXXXXXX")
    #   numerico → en el celular abre el teclado numérico
    #   clave    → oculta lo que se escribe (contraseña) y muestra el ojito
    #   col      → cuánto ocupa en la cuadrícula (por defecto COL_CAMPO)
    #   al_enter → función que se ejecuta al presionar Enter
    #   filtro   → tipo de dato permitido (ver FILTROS): "digitos", "letras"…
    #   max_largo→ máximo de caracteres; debajo del campo se ve el contador (3/10)
    #   mayusculas → en el celular abre el teclado en mayúsculas
    #
    # (Sprint 4, corrección del celular) En Android los formateadores de
    # Flutter (input_filter y max_length) desincronizan el teclado: la primera
    # letra queda pegada y no se puede borrar. En la app del celular no se
    # usan: limpiar_entrada aplica el filtro y el largo máximo en cada cambio
    # (también en la contraseña, que no tiene filtro) y se apagan el
    # autocorrector y las sugerencias del teclado. En Windows y en la web se
    # mantiene la configuración de siempre.
    en_celular = ES_MOVIL_APP
    if en_celular:
        filtro_flutter = None
        largo_flutter = None
        al_cambiar = _al_cambiar_filtrado(filtro, max_largo) if (filtro or max_largo) else None
    else:
        filtro_flutter = filtro_entrada(filtro)
        largo_flutter = max_largo
        al_cambiar = _al_cambiar_filtrado(filtro, max_largo) if filtro else None
    return ft.TextField(
        label=etiqueta, value=valor, hint_text=ayuda or None, dense=True,
        col=col or COL_CAMPO,
        password=clave, can_reveal_password=clave,
        keyboard_type=ft.KeyboardType.NUMBER if numerico else ft.KeyboardType.TEXT,
        on_submit=al_enter,
        input_filter=filtro_flutter,
        # (Sprint 4, corrección) Filtro real: limpia el texto en cada cambio
        # (ver limpiar_entrada). Es el que garantiza que no entren letras en
        # la cédula o el teléfono, y que el correo quede en minúsculas.
        on_change=al_cambiar,
        max_length=largo_flutter,
        # (Sprint 4, corrección del celular) Sin autocorrector ni sugerencias
        # en el celular, para que el teclado no arme palabras que se desfasen.
        autocorrect=not en_celular,
        enable_suggestions=not en_celular,
        capitalization=ft.TextCapitalization.CHARACTERS if mayusculas else None,
        # (Sprint 4, CC-06) Estilo uniforme: fondo blanco, borde suave, esquinas
        # redondeadas y borde verde al escribir. El contador (3/10) solo se ve en
        # los campos cortos (cédula, teléfono, período); en los largos se oculta
        # para no recargar la pantalla, aunque el límite sigue funcionando.
        filled=True, fill_color=ft.Colors.WHITE, border_radius=RADIO,
        border_color=COLOR_BORDE, focused_border_color=COLOR_PRIMARIO, focused_border_width=2,
        text_size=TAM_NORMAL,
        counter=None if (max_largo and max_largo <= 10) else "",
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
        # (Sprint 4, CC-06) Mismo estilo que los campos de texto.
        filled=True, fill_color=ft.Colors.WHITE, border_radius=RADIO,
        border_color=COLOR_BORDE, focused_border_color=COLOR_PRIMARIO, text_size=TAM_NORMAL,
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
        # (Sprint 4, CC-06) Borde suave y sombra ligera para separar la tarjeta del fondo.
        border=ft.Border.all(1, COLOR_BORDE),
        shadow=ft.BoxShadow(blur_radius=12, spread_radius=0, offset=ft.Offset(0, 2),
                            color="#140F2A3A"),
    )


# (Sprint 4, CC-06) Etiquetas de estado con color, para leer la tabla de un vistazo.
# clave del estado (en minúsculas) → (texto visible, color del texto, color de fondo)
ESTADOS = {
    "activo": ("Activo", COLOR_EXITO, COLOR_EXITO_CLARO),
    "activa": ("Activa", COLOR_EXITO, COLOR_EXITO_CLARO),
    "pagado": ("Pagado", COLOR_EXITO, COLOR_EXITO_CLARO),
    "pendiente": ("Pendiente", COLOR_ADVERTENCIA, COLOR_ADVERTENCIA_CLARO),
    "inactivo": ("Inactivo", COLOR_NEUTRO, COLOR_NEUTRO_CLARO),
    "retirado": ("Retirado", COLOR_NEUTRO, COLOR_NEUTRO_CLARO),
    "histórica": ("Histórica", COLOR_NEUTRO, COLOR_NEUTRO_CLARO),
}
# Columnas de las tablas que se muestran como etiqueta de estado.
COLUMNAS_ESTADO = {"estado", "activa_txt"}


def etiqueta_estado(valor: str) -> ft.Control:
    # Devuelve una "píldora" de color con el estado; si no se conoce, el texto normal.
    datos = ESTADOS.get(str(valor or "").strip().lower())
    if not datos:
        return texto(str(valor or ""), TAM_PEQUENO)
    visible, color, fondo = datos
    return ft.Container(
        content=ft.Text(visible, size=TAM_PEQUENO, weight=ft.FontWeight.W_600, color=color),
        bgcolor=fondo, border_radius=ft.BorderRadius.all(20),
        padding=ft.Padding.symmetric(horizontal=10, vertical=3),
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
            # (Sprint 4, CC-06) El estado se muestra como etiqueta de color.
            detalle = [ft.Row([texto(enc + ":", TAM_PEQUENO, color=COLOR_SECUNDARIO),
                               etiqueta_estado(fila.get(cl)) if cl in COLUMNAS_ESTADO
                               else texto(valor(fila, cl), TAM_PEQUENO)],
                              spacing=6, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)
                       for cl, enc in columnas if cl != principal]
            tarjetas.append(ft.Container(
                content=ft.Column([texto(valor(fila, principal), negrita=True), *detalle], spacing=2),
                padding=ft.Padding.all(12), border_radius=ft.BorderRadius.all(10),
                bgcolor=COLOR_PRIMARIO_CLARO if elegido else ft.Colors.WHITE,
                # (Sprint 4, CC-06) Borde suave; verde si es la tarjeta elegida.
                border=ft.Border.all(1.5 if elegido else 1, COLOR_PRIMARIO if elegido else COLOR_BORDE),
                # "f=fila" congela la fila de esta vuelta del for; sin eso, todas
                # las tarjetas apuntarían a la última fila.
                on_click=(lambda _e, f=fila: al_seleccionar(f)) if al_seleccionar else None,
            ))
        # STRETCH hace que cada tarjeta ocupe todo el ancho de la pantalla.
        return ft.Column(tarjetas, spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    # ---- TABLET / ESCRITORIO: tabla clásica ----
    tabla = ft.DataTable(
        # (Sprint 4, CC-06) Encabezados en verde oscuro y estados como etiqueta de color.
        columns=[ft.DataColumn(label=texto(enc, TAM_PEQUENO, negrita=True, color=COLOR_PRIMARIO))
                 for _, enc in columnas],
        rows=[ft.DataRow(
            cells=[ft.DataCell(content=etiqueta_estado(f.get(cl)) if cl in COLUMNAS_ESTADO
                               else texto(valor(f, cl), TAM_PEQUENO)) for cl, _ in columnas],
            selected=seleccionado is not None and f.get(clave_id) == seleccionado,
            on_select_change=(lambda _e, fila=f: al_seleccionar(fila)) if al_seleccionar else None,
        ) for f in filas],
        heading_row_color=COLOR_PRIMARIO_CLARO, column_spacing=24, bgcolor=ft.Colors.WHITE,
        border_radius=ft.BorderRadius.all(10),
        # (Sprint 4, CC-06) Filas de alto uniforme y líneas divisorias suaves.
        heading_row_height=44, data_row_min_height=44, data_row_max_height=48,
        divider_thickness=0.6,
    )
    # La tabla va dentro de una fila con desplazamiento: si no entra a lo
    # ancho (tablet), se puede mover de lado sin romper la pantalla.
    # (Sprint 4, CC-06) La tabla va dentro de un marco blanco con borde suave
    # que se ajusta a su ancho; si no cabe, la fila se desplaza de lado.
    return ft.Row([ft.Container(
        content=tabla, bgcolor=ft.Colors.WHITE, border=ft.Border.all(1, COLOR_BORDE),
        border_radius=ft.BorderRadius.all(12), clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )], scroll=ft.ScrollMode.AUTO)


# ------------------------------ Archivos ------------------------------
# (Sprint 4, versión web) Las descargas viven como máximo una hora.
DURACION_DESCARGA_SEG = 60 * 60


def publicar_descarga(ruta: Path) -> str:
    """(Sprint 4, web) Copia el PDF a assets/descargas y devuelve su enlace."""
    # Por qué así: el servidor web de Flet publica la carpeta assets/. Cada
    # PDF va en una subcarpeta con un nombre aleatorio largo (imposible de
    # adivinar), así solo quien lo generó recibe el enlace.
    from src import config   # aquí para no crear importaciones circulares
    base = config.CARPETA_DESCARGAS
    base.mkdir(parents=True, exist_ok=True)
    # Limpieza: se borran las descargas de más de una hora.
    ahora = time.time()
    for carpeta in base.iterdir():
        try:
            if carpeta.is_dir() and ahora - carpeta.stat().st_mtime > DURACION_DESCARGA_SEG:
                shutil.rmtree(carpeta, ignore_errors=True)
        except OSError:
            pass
    token = secrets.token_urlsafe(24)
    destino = base / token
    destino.mkdir()
    shutil.copy2(ruta, destino / ruta.name)
    return f"/descargas/{token}/{ruta.name}"


def _abrir_en_navegador(page: ft.Page, ruta: Path) -> None:
    """(Sprint 4, web) Muestra un diálogo con el botón «Abrir PDF»."""
    # El botón usa url=...: el navegador abre el PDF en otra pestaña con el
    # clic del usuario (si se abriera solo, el navegador lo bloquearía como
    # ventana emergente).
    try:
        enlace = publicar_descarga(ruta)
    except OSError:
        error(page, "No se pudo preparar el PDF para descargarlo. Intente de nuevo.")
        return
    page.show_dialog(ft.AlertDialog(
        modal=True,
        title=ft.Text("Reporte listo", size=TAM_TITULO, weight=ft.FontWeight.BOLD),
        content=ft.Text(f"Se generó «{ruta.name}». Pulse «Abrir PDF» para verlo o descargarlo.",
                        size=TAM_NORMAL, color=COLOR_TEXTO),
        actions=[ft.TextButton(content="Cerrar", on_click=lambda _e: page.pop_dialog()),
                 ft.FilledButton(content="Abrir PDF", icon=ft.Icons.PICTURE_AS_PDF,
                                 bgcolor=COLOR_PRIMARIO, url=enlace,
                                 on_click=lambda _e: page.pop_dialog())],
    ))


def _guardar_en_celular(page: ft.Page, ruta: Path) -> None:
    """(Sprint 4, celular) Abre el diálogo «Guardar» del teléfono con el PDF."""
    # Por qué así: en Android la app guarda el PDF en su carpeta privada, que
    # el usuario no puede ver. FilePicker.save_file abre el selector del
    # sistema (Descargas, Drive, etc.) y escribe ahí el PDF (src_bytes); desde
    # esa carpeta se abre con el visor de PDF del teléfono.
    # El FilePicker se crea aquí (dentro del clic) para que quede registrado
    # en la página; save_file es asíncrono, por eso se ejecuta con run_task.
    selector = ft.FilePicker()

    async def guardar() -> None:
        try:
            destino = await selector.save_file(
                dialog_title="Guardar reporte",
                file_name=ruta.name,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["pdf"],
                src_bytes=ruta.read_bytes(),
            )
        except Exception:   # el teléfono no permitió guardar o se canceló con error
            logging.getLogger(__name__).exception("No se pudo guardar el PDF en el teléfono")
            error(page, "No se pudo guardar el PDF en el teléfono. Intente de nuevo.")
            return
        if destino:
            aviso(page, f"Reporte guardado: {ruta.name}. Ábralo desde la carpeta que eligió.")
        else:
            aviso(page, "No se guardó el reporte (se canceló).")

    page.run_task(guardar)


def abrir_archivo(page: ft.Page, ruta: Path) -> None:
    """En escritorio abre el PDF; en celular/tablet informa dónde se guardó."""
    # (Sprint 4) Versión web: va primero, porque en un celular que abre el
    # enlace page.platform también dice ANDROID o IOS.
    if page.web:
        _abrir_en_navegador(page, ruta)
        return
    if page.platform in (ft.PagePlatform.ANDROID, ft.PagePlatform.IOS):
        # (Sprint 4, celular) Antes solo se mostraba la ruta interna, que el
        # usuario no puede abrir; ahora se ofrece guardarlo en el teléfono.
        _guardar_en_celular(page, ruta)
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
