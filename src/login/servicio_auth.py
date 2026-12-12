# ============================================================
# 📁 RUTA : src/login/servicio_auth.py
# 📌 ARCHIVO: servicio_auth.py
# 📝 RESUMEN: Inicio y cierre de sesión con Supabase Auth (RF01, HU01,
#             RNF01). Tras validar la contraseña, lee el perfil para
#             conocer el rol y bloquea a usuarios desactivados.
#             (Sprint 4, versión web) Al cerrar sesión también se libera
#             el cliente de Supabase de ese navegador.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ARQUITECTURA POR CAPAS (se repite en todos los módulos):
#   servicio_*.py → LÓGICA: valida, habla con la base, aplica reglas.
#                   No sabe nada de botones ni pantallas.
#   vista_*.py / ventana_*.py → PANTALLA: muestra controles y llama al servicio.
# Ventaja: se puede cambiar la pantalla (como pasamos de CustomTkinter a
# Flet) sin tocar la lógica, y la lógica se puede probar sin pantalla.
#
# ¿CÓMO FUNCIONA EL INICIO DE SESIÓN?
#   1. Se valida el formato del correo y que haya contraseña.
#   2. Supabase Auth compara la contraseña (guardada cifrada, nunca en texto).
#   3. Si es correcta, se lee la tabla perfiles para saber el ROL.
#   4. Si no tiene perfil o está desactivado, se cierra la sesión y se avisa.
#   5. Se guarda el usuario en src/sesion.py y se devuelve a la pantalla.
# ============================================================

from src import sesion
from src.conexion import liberar_cliente, obtener_cliente
from src.utils.mensajes import mensaje_amigable
from src.utils.validaciones import validar_correo


class ErrorAutenticacion(Exception):
    """Error con un mensaje listo para mostrar al usuario."""
    # Excepción propia: la pantalla atrapa SOLO este tipo de error y muestra
    # su texto; cualquier otro error inesperado queda en el log.


def iniciar_sesion(correo: str, contrasena: str) -> sesion.Usuario:
    # 1. Validaciones rápidas antes de ir a internet.
    ok, msg = validar_correo(correo)
    if not ok:
        raise ErrorAutenticacion(msg)
    if not contrasena:
        raise ErrorAutenticacion("Ingrese su contraseña.")

    # 2. Supabase verifica el correo y la contraseña.
    cliente = obtener_cliente()
    try:
        respuesta = cliente.auth.sign_in_with_password(
            {"email": correo.strip(), "password": contrasena}
        )
    except Exception as error:  # noqa: BLE001 — se traduce el mensaje
        # Ej.: "Invalid login credentials" → "Correo o contraseña incorrectos."
        # "from error" conserva el error original para el log.
        raise ErrorAutenticacion(mensaje_amigable(error)) from error

    # 3. Contraseña correcta: ahora se busca el perfil para conocer el rol.
    usuario_auth = respuesta.user
    try:
        # Equivale a: select id, nombres, rol, activo from perfiles where id = ... limit 1
        filas = (cliente.table("perfiles").select("id, nombres, rol, activo")
                 .eq("id", usuario_auth.id).limit(1).execute().data)
    except Exception as error:  # noqa: BLE001
        cerrar_sesion()
        raise ErrorAutenticacion(mensaje_amigable(error)) from error

    # 4. Controles de seguridad: sin perfil o desactivado → no entra.
    if not filas:
        cerrar_sesion()
        raise ErrorAutenticacion("Su usuario no tiene un perfil asignado. Contacte al administrador.")
    perfil = filas[0]
    if not perfil["activo"]:
        cerrar_sesion()
        raise ErrorAutenticacion("Su usuario está desactivado. Contacte al administrador.")

    # 5. Todo correcto: se arma el objeto Usuario y se guarda en la sesión.
    usuario = sesion.Usuario(
        id=usuario_auth.id, correo=usuario_auth.email,
        nombres=perfil["nombres"], rol=perfil["rol"],
    )
    sesion.iniciar(usuario)
    return usuario


def cerrar_sesion() -> None:
    try:
        # Invalida el token en Supabase: desde ese momento la base ya no
        # reconoce a este usuario.
        obtener_cliente().auth.sign_out()
    except Exception:  # noqa: BLE001 — cerrar sesión nunca debe bloquear la app
        pass
    # Se olvida el usuario en memoria (aunque falle internet).
    sesion.cerrar()
    # (Sprint 4, versión web) Se libera el cliente de este navegador; en
    # escritorio no hace nada.
    liberar_cliente()
