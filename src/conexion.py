# ============================================================
# 📁 RUTA : src/conexion.py
# 📌 ARCHIVO: conexion.py
# 📝 RESUMEN: Crea un único cliente de Supabase para toda la aplicación
#             (patrón Singleton). Usa solo la clave pública "anon": la
#             seguridad real la aplican las políticas RLS de la base.
#             (Sprint 4, versión web) Publicada con un enlace, cada
#             navegador recibe SU PROPIO cliente (con su propio token), así
#             nadie usa la sesión de otra persona. En escritorio sigue
#             siendo un único cliente, igual que antes.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿QUÉ ES EL "CLIENTE" DE SUPABASE?
# Es el objeto que sabe hablar con la base de datos en la nube. Con él se
# hacen todas las operaciones, por ejemplo:
#     obtener_cliente().table("socios").select("*").execute()
# equivale en SQL a:  select * from socios;
#
# ¿POR QUÉ UNO SOLO? (patrón de diseño Singleton)
# Al iniciar sesión, el cliente guarda el "token" del usuario. Si cada
# pantalla creara su propio cliente, perdería ese token y la base (RLS)
# lo trataría como un desconocido. Por eso todos los servicios piden el
# mismo cliente con obtener_cliente().
#
# (Sprint 4) ¿Y EN LA VERSIÓN WEB?
# El cliente guarda el token de QUIEN inició sesión. En la web un solo
# servidor atiende a todos; si todos compartieran el mismo cliente, el que
# entra después usaría el token (y los permisos) del anterior. Por eso en
# modo web hay un cliente por navegador, guardado con la clave de sesión
# (ver src/sesion.py, clave_sesion). Dentro de un mismo navegador sigue
# siendo un "Singleton": todas sus pantallas usan el mismo cliente.
# ============================================================

from supabase import Client, create_client  # librería oficial supabase-py

from src import config  # URL y clave leídas del archivo .env
from src import sesion  # (Sprint 4) clave de sesión del navegador en modo web

# Aquí se guarda el cliente una vez creado. Empieza vacío (None).
# El guion bajo inicial indica que es "privado": solo se usa en este archivo.
_cliente: Client | None = None

# (Sprint 4, versión web) Un cliente por navegador: clave de sesión → cliente.
_clientes_por_sesion: dict[str, Client] = {}


def _crear_cliente() -> Client:
    # Antes de conectarse, se revisa que el .env (o las variables de entorno
    # del servidor web) estén completos; si no, se lanza un error entendible.
    problemas = config.verificar_configuracion()
    if problemas:
        raise RuntimeError(" ".join(problemas))
    # Se crea el cliente con la URL y la clave pública.
    return create_client(config.SUPABASE_URL, config.SUPABASE_ANON_KEY)


def obtener_cliente() -> Client:
    """Devuelve el cliente de Supabase, creándolo la primera vez."""
    # "global" permite modificar la variable _cliente definida arriba.
    global _cliente
    clave = sesion.clave_sesion()   # None en escritorio
    if clave is None:
        # Escritorio: un único cliente para toda la aplicación (como antes).
        if _cliente is None:
            _cliente = _crear_cliente()
        # Las siguientes veces se devuelve el mismo cliente ya creado.
        return _cliente
    # Web: el cliente de ESTE navegador (se crea la primera vez).
    cliente = _clientes_por_sesion.get(clave)
    if cliente is None:
        cliente = _crear_cliente()
        _clientes_por_sesion[clave] = cliente
    return cliente


def liberar_cliente() -> None:
    """(Sprint 4) En modo web, olvida el cliente del navegador que se fue."""
    try:
        clave = sesion.clave_sesion()
    except RuntimeError:
        return
    if clave is not None:
        _clientes_por_sesion.pop(clave, None)
