# ============================================================
# 📁 RUTA : src/utils/mensajes.py
# 📌 ARCHIVO: mensajes.py
# 📝 RESUMEN: Traduce los errores técnicos de Supabase/PostgreSQL a
#             mensajes claros en español para el usuario (RNF03).
#             Nunca muestra trazas ni detalles internos en pantalla.
#             Apoya la usabilidad para dirigentes no técnicos (RNF03).
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# EL PROBLEMA: cuando la base rechaza algo, devuelve textos como
#   'duplicate key value violates unique constraint "socios_cedula_key"'
# Eso no le sirve a un dirigente de la junta.
#
# LA SOLUCIÓN: todos los servicios atrapan el error y llaman a
# mensaje_amigable(error). Esta función:
#   1. guarda el error técnico completo en logs/mingaagua.log (para el equipo);
#   2. devuelve una frase sencilla en español (para el usuario).
# ============================================================

import logging

# Registrador con nombre "mingaagua": escribe en el archivo configurado en
# src/config.py → configurar_logs().
log = logging.getLogger("mingaagua")

# Restricciones definidas en database/01_tablas.sql → mensaje para el usuario
# La clave es el NOMBRE de la restricción que aparece dentro del error.
# Si se agrega una restricción nueva en la base, se agrega aquí su mensaje.
MENSAJES_RESTRICCION = {
    "socios_cedula_key": "Ya existe un socio registrado con esa cédula.",
    "medidores_numero_key": "Ya existe un medidor con ese número.",
    "uq_lectura_medidor_periodo": "Ese medidor ya tiene una lectura registrada en el período indicado.",
    "ck_lectura_no_menor": "La lectura actual no puede ser menor que la anterior.",
    "ux_tarifas_una_activa": "Ya existe una tarifa activa. Desactívela antes de activar otra.",
    "planillas_lectura_id_key": "Esa lectura ya tiene una planilla generada.",
    "ck_pago_completo": "El pago debe registrar la fecha de cobro.",
}

# Códigos estándar de error de PostgreSQL (y de PostgREST, la capa de Supabase).
MENSAJES_CODIGO = {
    "23505": "El registro ya existe (dato duplicado).",                              # unique
    "23503": "No se puede completar: el registro está relacionado con otros datos.", # llave foránea
    "23514": "Uno de los datos no cumple las reglas del sistema.",                   # check
    "42501": "Su rol no tiene permiso para realizar esta acción.",                   # RLS / permisos
    "PGRST116": "No se encontró el registro solicitado.",                            # sin resultados
}


def mensaje_amigable(error: Exception) -> str:
    """Devuelve un mensaje entendible para el usuario y registra el detalle técnico en el log."""
    # %r guarda la representación completa del error (tipo y texto).
    log.error("Error técnico: %r", error)
    texto = str(error)

    # 1.º Lo más específico: ¿el error menciona una de nuestras restricciones?
    for restriccion, mensaje in MENSAJES_RESTRICCION.items():
        if restriccion in texto:
            return mensaje

    # 2.º ¿Trae un código de error conocido? getattr(..., None) evita fallar
    # si el error no tiene atributo "code".
    codigo = getattr(error, "code", None)
    if codigo in MENSAJES_CODIGO:
        return MENSAJES_CODIGO[codigo]

    # 3.º Casos reconocibles por el texto del error.
    if "row-level security" in texto:
        return MENSAJES_CODIGO["42501"]
    if "Invalid login credentials" in texto:
        return "Correo o contraseña incorrectos."
    if "Email not confirmed" in texto:
        return "El correo aún no ha sido confirmado. Revise su bandeja de entrada."
    if any(p in texto.lower() for p in ("connection", "timeout", "network", "name resolution")):
        return "No hay conexión con el servidor. Verifique su internet e intente de nuevo."

    # 4.º Si no se reconoce, mensaje general (el detalle quedó en el log).
    return "Ocurrió un error inesperado. Intente de nuevo o comuníquese con el administrador."
