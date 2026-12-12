# ============================================================
# 📁 RUTA : src/lecturas/servicio_lecturas.py
# 📌 ARCHIVO: servicio_lecturas.py
# 📝 RESUMEN: Registro de la lectura mensual (RF05, HU04, RNF05).
#             Toma como lectura anterior la última del medidor, calcula
#             el consumo, guarda la lectura y genera su planilla con la
#             tarifa activa (RF06). Rechaza lecturas menores o repetidas.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ES EL CORAZÓN DEL SISTEMA. Flujo al guardar una lectura:
#
#   1. ¿Hay sesión?            → si no, pide volver a ingresar
#   2. ¿Período AAAA-MM válido? → no se aceptan meses futuros
#   3. ¿Ya hay lectura ese mes? → se rechaza (HU04, criterio 2)
#   4. Lectura anterior = última lectura del medidor (0 si es la primera)
#   5. ¿Actual ≥ anterior?     → si es menor, se rechaza (HU04, criterio 2)
#   6. Se calcula consumo y valor con la tarifa activa (src/utils/calculos.py)
#   7. Se guarda la LECTURA
#   8. Se guarda la PLANILLA (estado "Pendiente")
#      └─ si la planilla falla, se BORRA la lectura del paso 7
#         ("compensación"): nunca queda una lectura sin su planilla.
# ============================================================

from src import sesion
from src.conexion import obtener_cliente
from src.utils.calculos import calcular_planilla
from src.utils.mensajes import mensaje_amigable
from src.utils.validaciones import convertir_numero, validar_lectura, validar_periodo


class ErrorLecturas(Exception):
    """Error con un mensaje listo para mostrar al usuario."""


def listar_medidores_activos() -> list[dict]:
    """Medidores activos de socios activos, con el nombre del socio."""
    try:
        # "socios!inner(...)" trae los datos del socio dueño de cada medidor
        # (como un JOIN en SQL). "inner" deja fuera los medidores cuyo socio
        # no cumple el filtro socios.estado = 'activo'.
        filas = (obtener_cliente().table("medidores")
                 .select("id, numero, socios!inner(cedula, nombres, apellidos, estado)")
                 .eq("estado", "activo").eq("socios.estado", "activo")
                 .order("numero").execute().data)
    except Exception as error:  # noqa: BLE001
        raise ErrorLecturas(mensaje_amigable(error)) from error
    # Se "aplana" cada fila a un diccionario simple para la pantalla:
    # {"id": 1, "numero": "MED-0001", "cedula": "...", "socio": "Guamán Pilco María José"}
    return [{
        "id": f["id"], "numero": f["numero"], "cedula": f["socios"]["cedula"],
        "socio": f"{f['socios']['apellidos']} {f['socios']['nombres']}",
    } for f in filas]


def obtener_lectura_anterior(medidor_id: int) -> float:
    """Última lectura registrada del medidor; 0 si es la primera."""
    try:
        # Lecturas del medidor ordenadas del mes más reciente al más antiguo;
        # limit(1) se queda solo con la última.
        filas = (obtener_cliente().table("lecturas").select("lectura_actual")
                 .eq("medidor_id", medidor_id).order("periodo", desc=True)
                 .limit(1).execute().data)
    except Exception as error:  # noqa: BLE001
        raise ErrorLecturas(mensaje_amigable(error)) from error
    # La lectura ACTUAL del mes pasado es la ANTERIOR de este mes.
    return float(filas[0]["lectura_actual"]) if filas else 0.0


def obtener_tarifa_activa() -> dict:
    # Solo puede haber una tarifa activa (lo garantiza la base de datos).
    try:
        filas = obtener_cliente().table("tarifas").select("*").eq("activa", True).limit(1).execute().data
    except Exception as error:  # noqa: BLE001
        raise ErrorLecturas(mensaje_amigable(error)) from error
    if not filas:
        raise ErrorLecturas("No hay una tarifa activa. El administrador debe configurarla primero.")
    return filas[0]


def previsualizar(medidor_id: int, texto_lectura: str) -> dict:
    """HU04 criterio 1: muestra el consumo y el valor antes de guardar."""
    # Se usa en el botón "Calcular consumo": calcula sin guardar nada.
    actual, msg = convertir_numero(texto_lectura, "La lectura actual")
    if actual is None:
        raise ErrorLecturas(msg)
    anterior = obtener_lectura_anterior(medidor_id)
    ok, msg = validar_lectura(anterior, actual)
    if not ok:
        raise ErrorLecturas(msg)
    tarifa = obtener_tarifa_activa()
    calculo = calcular_planilla(anterior, actual, tarifa)
    # **calculo agrega consumo_m3, excedente_m3 y valor_total al diccionario.
    return {"lectura_anterior": anterior, "lectura_actual": actual, "tarifa": tarifa, **calculo}


def registrar_lectura(medidor_id: int, periodo: str, texto_lectura: str) -> dict:
    """Guarda la lectura y su planilla. Si la planilla falla, deshace la lectura."""
    # Paso 1: debe haber alguien conectado (se guarda quién registró).
    usuario = sesion.actual()
    if usuario is None:
        raise ErrorLecturas("Su sesión terminó. Vuelva a iniciar sesión.")
    # Paso 2: período con formato correcto y no futuro.
    ok, msg = validar_periodo(periodo)
    if not ok:
        raise ErrorLecturas(msg)

    # Paso 3: no se repite el mismo medidor en el mismo mes.
    cliente = obtener_cliente()
    try:
        repetida = (cliente.table("lecturas").select("id").eq("medidor_id", medidor_id)
                    .eq("periodo", periodo).execute().data)
    except Exception as error:  # noqa: BLE001
        raise ErrorLecturas(mensaje_amigable(error)) from error
    if repetida:
        raise ErrorLecturas("Ese medidor ya tiene una lectura registrada en el período indicado.")

    # Pasos 4, 5 y 6: lectura anterior, validación y cálculo.
    datos = previsualizar(medidor_id, texto_lectura)

    # Paso 7: guardar la lectura.
    try:
        lectura = cliente.table("lecturas").insert({
            "medidor_id": medidor_id, "periodo": periodo,
            "lectura_anterior": datos["lectura_anterior"],
            "lectura_actual": datos["lectura_actual"],
            # Decimal → float porque el envío a Supabase es en formato JSON.
            "consumo_m3": float(datos["consumo_m3"]),
            "registrado_por": usuario.id,
        }).execute().data[0]
    except Exception as error:  # noqa: BLE001
        raise ErrorLecturas(mensaje_amigable(error)) from error

    # Paso 8: guardar la planilla (nace "Pendiente" por defecto en la base).
    try:
        planilla = cliente.table("planillas").insert({
            "lectura_id": lectura["id"], "tarifa_id": datos["tarifa"]["id"],
            "valor_total": float(datos["valor_total"]),
        }).execute().data[0]
    except Exception as error:  # noqa: BLE001
        try:  # compensación: no dejar una lectura sin planilla
            cliente.table("lecturas").delete().eq("id", lectura["id"]).execute()
        except Exception:  # noqa: BLE001
            pass
        raise ErrorLecturas(mensaje_amigable(error)) from error

    # Se devuelve todo para mostrar el resumen en pantalla.
    return {"lectura": lectura, "planilla": planilla, **datos}


def listar_lecturas(periodo: str) -> list[dict]:
    try:
        # Trae las lecturas del mes junto con el número de medidor, el socio
        # y la planilla (tres tablas relacionadas en una sola consulta).
        filas = (obtener_cliente().table("lecturas")
                 .select("periodo, lectura_anterior, lectura_actual, consumo_m3, "
                         "medidores(numero, socios(nombres, apellidos)), planillas(valor_total, estado)")
                 .eq("periodo", periodo).order("id").execute().data)
    except Exception as error:  # noqa: BLE001
        raise ErrorLecturas(mensaje_amigable(error)) from error
    resultado = []
    for f in filas:
        # Según la versión, Supabase devuelve la planilla como diccionario o
        # como lista de un elemento: se manejan ambos casos.
        planilla = f.get("planillas") or {}
        if isinstance(planilla, list):
            planilla = planilla[0] if planilla else {}
        socio = f["medidores"]["socios"]
        resultado.append({
            "medidor": f["medidores"]["numero"],
            "socio": f"{socio['apellidos']} {socio['nombres']}",
            "anterior": f["lectura_anterior"], "actual": f["lectura_actual"],
            "consumo": f["consumo_m3"], "valor": planilla.get("valor_total", "—"),
            "estado": planilla.get("estado", "—"),
        })
    return resultado
