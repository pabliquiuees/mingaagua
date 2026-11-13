# ============================================================
# 📁 RUTA : src/conexion.py
# 📌 ARCHIVO: conexion.py
# 📝 RESUMEN: Crea un único cliente de Supabase para toda la aplicación
#             (patrón Singleton). Usa solo la clave pública "anon": la
#             seguridad real la aplican las políticas RLS de la base.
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
# ============================================================

from supabase import Client, create_client  # librería oficial supabase-py

from src import config  # URL y clave leídas del archivo .env

# Aquí se guarda el cliente una vez creado. Empieza vacío (None).
# El guion bajo inicial indica que es "privado": solo se usa en este archivo.
_cliente: Client | None = None


def obtener_cliente() -> Client:
    """Devuelve el cliente de Supabase, creándolo la primera vez."""
    # "global" permite modificar la variable _cliente definida arriba.
    global _cliente
    if _cliente is None:
        # Antes de conectarse, se revisa que el .env esté completo; si no,
        # se lanza un error con un mensaje entendible.
        problemas = config.verificar_configuracion()
        if problemas:
            raise RuntimeError(" ".join(problemas))
        # Primera vez: se crea el cliente con la URL y la clave pública.
        _cliente = create_client(config.SUPABASE_URL, config.SUPABASE_ANON_KEY)
    # Las siguientes veces se devuelve el mismo cliente ya creado.
    return _cliente
