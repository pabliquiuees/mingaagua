# ============================================================
# 📁 RUTA : src/cobros/servicio_cobros.py
# 📌 ARCHIVO: servicio_cobros.py
# 📝 RESUMEN: Cobro de planillas (RF06, HU06) y configuración de la
#             tarifa (RF07, HU05). Una planilla pagada no se vuelve a
#             cobrar; al cambiar la tarifa, las planillas existentes
#             conservan el valor con el que se generaron.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# DOS RESPONSABILIDADES:
#   1. PLANILLAS: listar (con filtros) y registrar el pago.
#   2. TARIFAS:   listar el historial y crear/activar una nueva tarifa.
#
# CRITERIOS DE ACEPTACIÓN:
#   HU06-1 Planilla pendiente → al cobrar pasa a «Pagado» con fecha y usuario.
#   HU06-2 Planilla ya pagada → no se puede cobrar otra vez.
#   HU05-1 Nueva tarifa activada → las planillas NUEVAS la usan.
#   HU05-2 Planillas ya generadas → NO cambian (cada una guarda su valor).
# ============================================================

from datetime import date, datetime, timezone

from src import sesion
from src.conexion import obtener_cliente
from src.utils.mensajes import mensaje_amigable
from src.utils.validaciones import convertir_numero


class ErrorCobros(Exception):
    """Error con un mensaje listo para mostrar al usuario."""


# ------------------------------ PLANILLAS ------------------------------

def _aplanar(f: dict) -> dict:
    # Supabase devuelve los datos "anidados" (planilla → lectura → medidor → socio).
    # Esta función los convierte en un diccionario plano, fácil de mostrar
    # en una tabla y de usar en los reportes PDF.
    lectura = f["lecturas"]
    socio = lectura["medidores"]["socios"]
    return {
        "id": f["id"], "periodo": lectura["periodo"],
        "cedula": socio["cedula"], "socio": f"{socio['apellidos']} {socio['nombres']}",
        "sector": socio.get("sector") or "",
        "medidor": lectura["medidores"]["numero"], "consumo": float(lectura["consumo_m3"]),
        "valor": float(f["valor_total"]), "estado": f["estado"], "fecha_pago": f["fecha_pago"],
    }


# Columnas que se piden: datos de la planilla + su lectura + el medidor + el socio.
# "!inner" permite filtrar por columnas de las tablas relacionadas
# (por ejemplo, por lecturas.periodo).
_SELECT_PLANILLA = ("id, valor_total, estado, fecha_pago, "
                    "lecturas!inner(periodo, consumo_m3, medidores!inner(numero, "
                    "socios!inner(cedula, nombres, apellidos, sector)))")


def listar_planillas(estado: str | None = None, periodo: str | None = None,
                     texto: str = "") -> list[dict]:
    # Filtros opcionales: estado ("Pendiente"/"Pagado"), período (AAAA-MM) y
    # texto (cédula o nombre). Se usa en Cobros y en los Reportes.
    try:
        consulta = obtener_cliente().table("planillas").select(_SELECT_PLANILLA)
        if estado:
            consulta = consulta.eq("estado", estado)
        if periodo:
            consulta = consulta.eq("lecturas.periodo", periodo)
        filas = [_aplanar(f) for f in consulta.execute().data]
    except Exception as error:  # noqa: BLE001
        raise ErrorCobros(mensaje_amigable(error)) from error
    # El filtro por texto se hace aquí en Python porque busca en el nombre
    # completo ya armado ("apellidos nombres").
    texto = (texto or "").strip().lower()
    if texto:
        filas = [f for f in filas if texto in f["cedula"] or texto in f["socio"].lower()]
    # Orden alfabético por socio y, dentro de cada socio, por período.
    return sorted(filas, key=lambda f: (f["socio"], f["periodo"]))


def registrar_pago(planilla_id: int) -> dict:
    """HU06: pasa a 'Pagado' con fecha y usuario; no permite cobrar dos veces."""
    usuario = sesion.actual()
    if usuario is None:
        raise ErrorCobros("Su sesión terminó. Vuelva a iniciar sesión.")
    try:
        # UPDATE planillas SET estado='Pagado', fecha_pago=ahora, cobrado_por=usuario
        # WHERE id = planilla_id AND estado = 'Pendiente'
        # La condición "estado = 'Pendiente'" es la clave de HU06-2: si ya
        # estaba pagada, no se actualiza ninguna fila.
        filas = (obtener_cliente().table("planillas").update({
            "estado": "Pagado",
            # Fecha y hora en UTC (estándar); la base la guarda con zona horaria.
            "fecha_pago": datetime.now(timezone.utc).isoformat(),
            "cobrado_por": usuario.id,
        }).eq("id", planilla_id).eq("estado", "Pendiente").execute().data)
    except Exception as error:  # noqa: BLE001
        raise ErrorCobros(mensaje_amigable(error)) from error
    # Ninguna fila actualizada = ya estaba pagada (o no existe).
    if not filas:
        raise ErrorCobros("Esta planilla ya fue pagada o no existe. No se puede cobrar otra vez.")
    return filas[0]


# ------------------------------- TARIFAS -------------------------------

def listar_tarifas() -> list[dict]:
    # Historial de tarifas, de la más reciente a la más antigua.
    try:
        return (obtener_cliente().table("tarifas").select("*")
                .order("vigente_desde", desc=True).order("id", desc=True).execute().data)
    except Exception as error:  # noqa: BLE001
        raise ErrorCobros(mensaje_amigable(error)) from error


def crear_tarifa(texto_base: str, texto_incluidos: str, texto_adicional: str) -> dict:
    """HU05: la nueva tarifa queda activa y la anterior se desactiva."""
    # 1. Convierte y valida los tres valores escritos por el usuario.
    valores = {}
    for clave, texto, campo in (
        ("valor_base", texto_base, "El valor base"),
        ("m3_incluidos", texto_incluidos, "Los m³ incluidos"),
        ("valor_m3_adicional", texto_adicional, "El valor por m³ adicional"),
    ):
        numero, msg = convertir_numero(texto, campo)
        if numero is None:
            raise ErrorCobros(msg)
        valores[clave] = numero

    cliente = obtener_cliente()
    try:
        # 2. Se recuerda cuál era la tarifa activa (por si hay que deshacer).
        anteriores = cliente.table("tarifas").select("id").eq("activa", True).execute().data
        # 3. Se desactiva la tarifa actual (la base solo permite UNA activa).
        cliente.table("tarifas").update({"activa": False}).eq("activa", True).execute()
        try:
            # 4. Se crea la nueva tarifa ya activa, vigente desde hoy.
            return cliente.table("tarifas").insert({
                **valores, "vigente_desde": date.today().isoformat(), "activa": True,
            }).execute().data[0]
        except Exception:
            # 5. Si no se pudo crear, se reactiva la anterior para que nunca
            #    quede la junta sin tarifa (compensación).
            for t in anteriores:  # compensación: reactivar la tarifa anterior
                cliente.table("tarifas").update({"activa": True}).eq("id", t["id"]).execute()
            raise
    except Exception as error:  # noqa: BLE001
        raise ErrorCobros(mensaje_amigable(error)) from error
