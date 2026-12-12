# ============================================================
# 📁 RUTA : src/sesion.py
# 📌 ARCHIVO: sesion.py
# 📝 RESUMEN: Guarda en memoria el usuario que inició sesión y su rol,
#             y define qué módulos puede usar cada rol (RF01, HU01).
#             (Sprint 4, versión web) Cuando la app se publica con un enlace,
#             varias personas la usan a la vez desde el mismo servidor; por
#             eso el usuario se guarda POR SESIÓN DEL NAVEGADOR (clave_sesion)
#             y nunca se mezcla un usuario con otro.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿PARA QUÉ SIRVE?
# Cuando alguien inicia sesión (src/login/servicio_auth.py) se guarda aquí
# quién es y qué rol tiene. Después:
#   · el menú (src/app_principal.py) pregunta usuario.puede("cobros") para
#     decidir qué botones mostrar;
#   · los servicios usan sesion.actual().id para registrar quién tomó una
#     lectura o quién cobró una planilla.
#
# OJO: ocultar un botón NO es la seguridad real. La seguridad real está en
# la base de datos (database/02_politicas_rls.sql). Esta tabla de permisos
# debe coincidir con esas políticas para que el usuario no vea botones que
# luego la base le va a rechazar.
#
# (Sprint 4) ¿POR QUÉ "POR SESIÓN" EN LA VERSIÓN WEB?
# En escritorio cada persona ejecuta su propia copia del programa, así que
# basta una variable global. En la web (web.py) UN solo servidor atiende a
# todos los navegadores: si se usara la variable global, el usuario B vería
# la sesión del usuario A. Por eso, en modo web, cada navegador tiene su
# propia "clave de sesión" (la entrega Flet en ft.context.page.session.id) y
# el usuario se guarda en un diccionario con esa clave.
# Si en modo web no se puede saber de qué navegador viene la llamada, se
# lanza un error en lugar de usar la variable global (falla cerrada: es
# preferible un error a mostrarle a alguien los datos de otra persona).
# ============================================================

import os                          # (Sprint 4) saber si corre en modo web
from dataclasses import dataclass  # crea clases de datos sin escribir __init__

# Módulos habilitados por rol (coincide con las políticas RLS de la base)
# Diccionario: rol → conjunto de módulos que puede abrir.
PERMISOS = {
    "administrador": {"socios", "lecturas", "cobros", "tarifas", "reportes"},  # todo
    "tesorero": {"cobros", "reportes"},                                        # dinero
    "lector": {"lecturas"},                                                    # campo
}


@dataclass
class Usuario:
    """Datos del usuario conectado. @dataclass genera el constructor solo."""
    id: str        # uuid de Supabase Auth (el mismo de la tabla perfiles)
    correo: str
    nombres: str
    rol: str       # 'administrador', 'tesorero' o 'lector'

    def puede(self, modulo: str) -> bool:
        # Devuelve True si el módulo está en el conjunto de su rol.
        # .get(self.rol, set()) devuelve un conjunto vacío si el rol no existe,
        # así un rol desconocido no puede abrir nada.
        return modulo in PERMISOS.get(self.rol, set())


# Usuario que inició sesión en esta ejecución del programa (None = nadie).
# Se usa en escritorio y en las pruebas automáticas.
_usuario_actual: Usuario | None = None

# (Sprint 4, versión web) Usuarios conectados, uno por navegador:
# clave de sesión de Flet → Usuario.
_usuarios_por_sesion: dict[str, Usuario] = {}


def modo_web() -> bool:
    # web.py pone MINGAAGUA_WEB=1 antes de arrancar el servidor.
    return os.getenv("MINGAAGUA_WEB", "") == "1"


def clave_sesion() -> str | None:
    """Clave del navegador que hizo la llamada (solo en modo web)."""
    # En escritorio devuelve None y se usa la variable global de siempre.
    if not modo_web():
        return None
    try:
        import flet as ft   # se importa aquí para que las pruebas no dependan de Flet
        return ft.context.page.session.id
    except Exception as error:  # noqa: BLE001
        # Falla cerrada: sin saber quién llama, no se entrega ningún usuario.
        raise RuntimeError("No se pudo identificar la sesión del navegador.") from error


def iniciar(usuario: Usuario) -> None:
    # Se llama una vez, cuando la contraseña fue correcta.
    global _usuario_actual
    clave = clave_sesion()
    if clave is None:
        _usuario_actual = usuario              # escritorio
    else:
        _usuarios_por_sesion[clave] = usuario  # web: solo para este navegador


def actual() -> Usuario | None:
    # Cualquier parte del programa puede preguntar quién está conectado.
    clave = clave_sesion()
    if clave is None:
        return _usuario_actual
    return _usuarios_por_sesion.get(clave)


def cerrar() -> None:
    # Al cerrar sesión se olvida el usuario.
    global _usuario_actual
    try:
        clave = clave_sesion()
    except RuntimeError:
        return   # sin sesión identificable no hay nada que olvidar
    if clave is None:
        _usuario_actual = None
    else:
        _usuarios_por_sesion.pop(clave, None)
