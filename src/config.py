# ============================================================
# 📁 RUTA : src/config.py
# 📌 ARCHIVO: config.py
# 📝 RESUMEN: Lee la configuración desde el archivo .env (nunca se
#             escriben claves en el código, RNF02). Define rutas, nombre
#             de la junta, los créditos del equipo y la configuración
#             del registro de errores.
#             (Sprint 4, versión web) En el servidor web los datos de
#             Supabase llegan como variables de entorno (no hay .env), y
#             los PDF se publican en assets/descargas para descargarlos.
#             (Sprint 4, app de celular) En Android/iPhone la carpeta de la
#             app es de solo lectura: los PDF y el registro de errores se
#             guardan en la carpeta de datos que Flet le da a la app.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿POR QUÉ UN ARCHIVO DE CONFIGURACIÓN?
# Todo lo que puede cambiar de una junta a otra (la dirección de Supabase,
# la clave, el nombre de la junta) vive en el archivo .env y se lee aquí
# una sola vez. El resto del programa importa estas constantes con
# `from src import config` y nunca escribe datos sensibles en el código.
# Así el mismo programa sirve para cualquier junta del Ecuador: solo se
# cambia el .env.
# ============================================================

import logging          # registro de errores técnicos en un archivo
import os               # para leer variables de entorno
import sys              # (Sprint 4, celular) saber si corre en Android o iPhone
from pathlib import Path  # manejo de rutas que funciona en Windows, macOS y Linux

from dotenv import load_dotenv  # librería que carga el archivo .env

# Carpeta raíz del proyecto. __file__ es este archivo (src/config.py);
# .parent es la carpeta src/ y .parent.parent es la raíz mingaagua/.
RAIZ_PROYECTO = Path(__file__).resolve().parent.parent

# Lee el archivo .env de la raíz y copia sus valores a las variables de entorno.
load_dotenv(RAIZ_PROYECTO / ".env")

# Datos de conexión a Supabase (se copian de Project Settings → API).
# os.getenv("NOMBRE", "") devuelve "" si la variable no existe; .strip()
# quita espacios accidentales al inicio o al final.
SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "").strip()

# Nombre que aparece en la pantalla de ingreso y en los reportes PDF.
NOMBRE_JUNTA = os.getenv("NOMBRE_JUNTA", "Junta de Agua").strip()

# Carpetas donde la aplicación guarda los PDF generados y el registro de errores.
CARPETA_REPORTES = RAIZ_PROYECTO / "reportes_generados"
CARPETA_LOGS = RAIZ_PROYECTO / "logs"
# (Sprint 4, versión web) Carpeta pública desde donde el navegador descarga
# los PDF. Cada reporte va en una subcarpeta con nombre aleatorio y se borra
# a la hora (ver ui.publicar_descarga). Esta carpeta NO se sube a GitHub.
CARPETA_ASSETS = RAIZ_PROYECTO / "assets"
CARPETA_DESCARGAS = CARPETA_ASSETS / "descargas"

# (Sprint 4, app de celular) Cuando la app instalada (.apk) corre en Android
# o iPhone, su propia carpeta no se puede escribir. Flet entrega una carpeta
# de datos privada de la app en la variable FLET_APP_STORAGE_DATA; ahí se
# guardan los PDF y el registro de errores. En Windows, macOS y la versión
# web no cambia nada.
# sys.getandroidapilevel solo existe en el Python de Android.
ES_MOVIL = hasattr(sys, "getandroidapilevel") or sys.platform in ("android", "ios")
_CARPETA_DATOS_APP = os.getenv("FLET_APP_STORAGE_DATA", "").strip()
if ES_MOVIL and _CARPETA_DATOS_APP:
    CARPETA_REPORTES = Path(_CARPETA_DATOS_APP) / "reportes_generados"
    CARPETA_LOGS = Path(_CARPETA_DATOS_APP) / "logs"

APP_NOMBRE = "MingaAgua"
APP_VERSION = "1.0.0"

# Créditos del proyecto (pantalla de ingreso y «Acerca de»)
UNIVERSIDAD = "Universidad de Especialidades Espíritu Santo (UEES)"
ASIGNATURA = "Ingeniería de Software II"
DOCENTE = "Ing. García Velasquez Victoria De Lourdes"
# Lista de tuplas (nombre, rol). Se usa en src/utils/ui.py para mostrar el equipo.
EQUIPO = [
    ("Alvear Mora, Odeth Anai", "Equipo de desarrollo"),
    ("Bejar Martillo, Daniel Fabricio", "Equipo de desarrollo"),
    ("Quichimbo Collaguazo, Pablo Gonzalo", "Scrum Master y equipo de desarrollo"),
    ("Quimi Cobos, Andrés Alberto", "Equipo de desarrollo"),
    ("Zambrano Salazar, Lirys Nayely", "Equipo de desarrollo"),
]


def configurar_logs() -> None:
    """Guarda los errores técnicos en logs/mingaagua.log (no se muestran al usuario)."""
    # Crea la carpeta logs/ si no existe (exist_ok=True evita error si ya está).
    # (Sprint 4, celular) parents=True crea también la carpeta de datos de la
    # app si aún no existe. Si no se puede escribir, la app sigue funcionando
    # y los errores técnicos solo se registran en la consola.
    try:
        CARPETA_LOGS.mkdir(parents=True, exist_ok=True)
    except OSError:
        logging.basicConfig(level=logging.INFO,
                            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
        return
    # A partir de aquí, cada log.info(), log.error(), etc. se escribe en el
    # archivo con fecha, hora, nivel y mensaje. El usuario solo ve mensajes
    # amigables (ver src/utils/mensajes.py); el detalle técnico queda aquí
    # para que el equipo pueda revisar qué falló.
    logging.basicConfig(
        filename=CARPETA_LOGS / "mingaagua.log",
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        encoding="utf-8",
    )


def verificar_configuracion() -> list[str]:
    """Devuelve la lista de problemas de configuración (vacía si todo está bien)."""
    # Se llama al arrancar (src/main.py). Si falta algo, la aplicación
    # muestra estos mensajes en lugar de fallar con un error técnico.
    problemas = []
    if not SUPABASE_URL.startswith("https://"):
        problemas.append("Falta SUPABASE_URL en el archivo .env (debe empezar con https://).")
    if not SUPABASE_ANON_KEY:
        problemas.append("Falta SUPABASE_ANON_KEY en el archivo .env.")
    return problemas
