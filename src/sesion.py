# ============================================================
# 📁 RUTA : src/sesion.py
# 📌 ARCHIVO: sesion.py
# 📝 RESUMEN: Guarda en memoria el usuario que inició sesión y su rol,
#             y define qué módulos puede usar cada rol (RF01, HU01).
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
# ============================================================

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
_usuario_actual: Usuario | None = None


def iniciar(usuario: Usuario) -> None:
    # Se llama una vez, cuando la contraseña fue correcta.
    global _usuario_actual
    _usuario_actual = usuario


def actual() -> Usuario | None:
    # Cualquier parte del programa puede preguntar quién está conectado.
    return _usuario_actual


def cerrar() -> None:
    # Al cerrar sesión se olvida el usuario.
    global _usuario_actual
    _usuario_actual = None
