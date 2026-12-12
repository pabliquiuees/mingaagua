# ============================================================
# 📁 RUTA : src/socios/servicio_socios.py
# 📌 ARCHIVO: servicio_socios.py
# 📝 RESUMEN: Lógica de socios y medidores (RF02, RF03, RF04; HU02, HU03):
#             registrar, buscar, editar y desactivar socios con cédula
#             validada; asignar medidores con número único a socios activos.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# CÓMO SE LEEN LAS CONSULTAS A SUPABASE (supabase-py):
#   obtener_cliente().table("socios")   → FROM socios
#       .select("*")                      → SELECT *
#       .eq("estado", "activo")           → WHERE estado = 'activo'
#       .order("apellidos")               → ORDER BY apellidos
#       .execute().data                   → ejecuta y devuelve una lista de diccionarios
#   .insert({...})  → INSERT        .update({...})  → UPDATE
#
# MANEJO DE ERRORES (igual en todos los servicios):
#   · Si el dato del usuario está mal → ErrorSocios("mensaje claro").
#   · Si falla la base o internet → se traduce con mensaje_amigable().
#   La pantalla solo atrapa ErrorSocios y muestra su texto.
#
# CRITERIOS DE ACEPTACIÓN:
#   HU02: cédula válida y nueva → socio activo; inválida o repetida → se rechaza con el motivo.
#   HU03: medidor nuevo a socio activo → queda vinculado; número repetido → se impide.
# ============================================================

from src.conexion import obtener_cliente
from src.utils.mensajes import mensaje_amigable
from src.utils.validaciones import validar_cedula, validar_nombre, validar_telefono


class ErrorSocios(Exception):
    """Error con un mensaje listo para mostrar al usuario."""


def _validar_datos(datos: dict) -> dict:
    # Recibe lo que el usuario escribió en el formulario, por ejemplo:
    # {"cedula": " 1710034065", "nombres": "maría josé", ...}
    # 1. Quita espacios de todos los campos (None se vuelve "").
    limpio = {k: (v or "").strip() for k, v in datos.items()}
    # 2. Valida cada campo; en el primer error se detiene y avisa el motivo.
    for ok, msg in (
        validar_cedula(limpio.get("cedula", "")),
        validar_nombre(limpio.get("nombres", ""), "Los nombres"),
        validar_nombre(limpio.get("apellidos", ""), "Los apellidos"),
        validar_telefono(limpio.get("telefono", "")),
    ):
        if not ok:
            raise ErrorSocios(msg)
    # 3. Normaliza: "maría josé" → "María José" (mayúscula inicial en cada palabra).
    limpio["nombres"] = limpio["nombres"].title()
    limpio["apellidos"] = limpio["apellidos"].title()
    # 4. Campos opcionales vacíos se guardan como NULL en la base (None).
    limpio["telefono"] = limpio.get("telefono") or None
    limpio["sector"] = limpio.get("sector") or None
    return limpio


# ------------------------------- SOCIOS -------------------------------

def listar_socios(texto: str = "", solo_activos: bool = False) -> list[dict]:
    """Busca por cédula, nombres o apellidos."""
    try:
        consulta = obtener_cliente().table("socios").select("*").order("apellidos")
        # Se cambian comas por espacios porque la coma separa condiciones en el filtro "or".
        texto = (texto or "").strip().replace(",", " ")
        if texto:
            # ilike = "contiene", sin importar mayúsculas; los % son comodines.
            # Equivale a: WHERE cedula ILIKE '%texto%' OR nombres ILIKE ... OR apellidos ILIKE ...
            patron = f"%{texto}%"
            consulta = consulta.or_(
                f"cedula.ilike.{patron},nombres.ilike.{patron},apellidos.ilike.{patron}"
            )
        if solo_activos:
            consulta = consulta.eq("estado", "activo")
        return consulta.execute().data
    except Exception as error:  # noqa: BLE001
        raise ErrorSocios(mensaje_amigable(error)) from error


def registrar_socio(datos: dict) -> dict:
    """HU02: la cédula debe ser válida y no estar registrada."""
    limpio = _validar_datos(datos)
    cliente = obtener_cliente()
    try:
        # Se revisa antes si la cédula ya existe para dar un mensaje claro.
        # (La base también lo impide con "unique", por si dos personas
        # guardan la misma cédula al mismo tiempo.)
        existe = cliente.table("socios").select("id").eq("cedula", limpio["cedula"]).execute().data
        if existe:
            raise ErrorSocios("Ya existe un socio registrado con esa cédula.")
        # INSERT; .data[0] es el socio recién creado (con su id y estado 'activo').
        return cliente.table("socios").insert({
            "cedula": limpio["cedula"], "nombres": limpio["nombres"],
            "apellidos": limpio["apellidos"], "telefono": limpio["telefono"],
            "sector": limpio["sector"],
        }).execute().data[0]
    except ErrorSocios:
        raise   # nuestro propio error: se deja pasar tal cual
    except Exception as error:  # noqa: BLE001
        raise ErrorSocios(mensaje_amigable(error)) from error


def actualizar_socio(socio_id: int, datos: dict) -> dict:
    # Mismas validaciones que al registrar.
    limpio = _validar_datos(datos)
    try:
        filas = obtener_cliente().table("socios").update({
            "cedula": limpio["cedula"], "nombres": limpio["nombres"],
            "apellidos": limpio["apellidos"], "telefono": limpio["telefono"],
            "sector": limpio["sector"],
        }).eq("id", socio_id).execute().data
    except Exception as error:  # noqa: BLE001
        raise ErrorSocios(mensaje_amigable(error)) from error
    # Si no volvió ninguna fila, el socio no existe o la base (RLS) no lo permitió.
    if not filas:
        raise ErrorSocios("No se pudo actualizar: el socio no existe o no tiene permiso.")
    return filas[0]


def cambiar_estado_socio(socio_id: int, activo: bool) -> None:
    """Los socios no se borran (conservan su historial): se desactivan."""
    try:
        obtener_cliente().table("socios").update(
            {"estado": "activo" if activo else "inactivo"}
        ).eq("id", socio_id).execute()
    except Exception as error:  # noqa: BLE001
        raise ErrorSocios(mensaje_amigable(error)) from error


# ------------------------------ MEDIDORES ------------------------------

def listar_medidores(socio_id: int) -> list[dict]:
    # Todos los medidores de un socio (activos y retirados), ordenados por número.
    try:
        return (obtener_cliente().table("medidores").select("*")
                .eq("socio_id", socio_id).order("numero").execute().data)
    except Exception as error:  # noqa: BLE001
        raise ErrorSocios(mensaje_amigable(error)) from error


def asignar_medidor(socio_id: int, numero: str) -> dict:
    """HU03: número único y solo a socios activos."""
    # Se guarda en mayúsculas para que "med-1" y "MED-1" no se tomen como distintos.
    numero = (numero or "").strip().upper()
    if not numero or len(numero) > 30:
        raise ErrorSocios("Ingrese el número del medidor (máximo 30 caracteres).")
    cliente = obtener_cliente()
    try:
        # Regla 1: el socio debe existir y estar activo.
        socio = cliente.table("socios").select("estado").eq("id", socio_id).execute().data
        if not socio:
            raise ErrorSocios("El socio seleccionado no existe.")
        if socio[0]["estado"] != "activo":
            raise ErrorSocios("Solo se puede asignar un medidor a un socio activo.")
        # Regla 2: el número de medidor no puede repetirse.
        if cliente.table("medidores").select("id").eq("numero", numero).execute().data:
            raise ErrorSocios("Ya existe un medidor con ese número.")
        return cliente.table("medidores").insert(
            {"socio_id": socio_id, "numero": numero}
        ).execute().data[0]
    except ErrorSocios:
        raise
    except Exception as error:  # noqa: BLE001
        raise ErrorSocios(mensaje_amigable(error)) from error


def retirar_medidor(medidor_id: int) -> None:
    # No se borra: pasa a "retirado" para conservar sus lecturas pasadas,
    # y deja de aparecer en la pantalla de lecturas.
    try:
        obtener_cliente().table("medidores").update({"estado": "retirado"}).eq("id", medidor_id).execute()
    except Exception as error:  # noqa: BLE001
        raise ErrorSocios(mensaje_amigable(error)) from error
