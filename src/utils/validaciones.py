# ============================================================
# 📁 RUTA : src/utils/validaciones.py
# 📌 ARCHIVO: validaciones.py
# 📝 RESUMEN: Validaciones de datos de entrada (RF02, RF03, RF05, RNF05):
#             cédula ecuatoriana con dígito verificador, teléfono,
#             nombres, período AAAA-MM, lecturas y valores de tarifa.
#             Cada función devuelve (es_valido, mensaje_de_error).
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿POR QUÉ ESTÁN SEPARADAS?
# Son funciones "puras": reciben un dato y responden si es válido, sin
# tocar la base de datos ni la pantalla. Por eso se pueden probar
# automáticamente con pytest (tests/test_validaciones.py) sin internet.
#
# CONVENCIÓN: casi todas devuelven una tupla (es_valido, mensaje).
#   (True, "")                          → el dato está bien
#   (False, "La cédula debe tener...")  → el dato está mal y por qué
# La pantalla muestra ese mensaje tal cual al usuario (RNF03: mensajes claros).
# ============================================================

import re                   # expresiones regulares: patrones de texto
from datetime import date   # fecha de hoy, para no aceptar meses futuros

# Patrones precompilados (se compilan una vez y se reutilizan, más rápido).
# Período: 4 dígitos, guion y un mes de 01 a 12. Ej.: 2026-11
PATRON_PERIODO = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
# Nombre: letras (incluye tildes, ü y ñ), apóstrofo, espacio, punto o guion;
# entre 2 y 80 caracteres. Ej.: "María José", "O'Brien", "Ñúñez".
PATRON_NOMBRE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' .-]{2,80}$")


def validar_cedula(cedula: str) -> tuple[bool, str]:
    """Valida una cédula ecuatoriana de 10 dígitos (algoritmo módulo 10)."""
    # (cedula or "") evita error si llega None; strip() quita espacios.
    cedula = (cedula or "").strip()

    # Regla 1: exactamente 10 números.
    if not re.fullmatch(r"\d{10}", cedula):
        return False, "La cédula debe tener exactamente 10 dígitos numéricos."

    # Regla 2: los dos primeros dígitos son la provincia (01 a 24),
    # o 30 para ecuatorianos registrados en el exterior.
    provincia = int(cedula[:2])
    if not (1 <= provincia <= 24 or provincia == 30):
        return False, "Los dos primeros dígitos no corresponden a una provincia válida."

    # Regla 3: para personas naturales el tercer dígito va de 0 a 5.
    if int(cedula[2]) >= 6:
        return False, "El tercer dígito de una cédula de persona natural debe ser menor que 6."

    # Regla 4: dígito verificador (algoritmo módulo 10 del Registro Civil).
    # Se multiplican los 9 primeros dígitos por 2,1,2,1,2,1,2,1,2.
    # Si un producto pasa de 9, se le resta 9. Se suman todos.
    coeficientes = [2, 1, 2, 1, 2, 1, 2, 1, 2]
    suma = 0
    for digito, coef in zip(cedula[:9], coeficientes):
        producto = int(digito) * coef
        suma += producto - 9 if producto > 9 else producto

    # El verificador es lo que le falta a la suma para llegar a la siguiente
    # decena (si la suma ya es múltiplo de 10, el verificador es 0).
    # Ejemplo con 1710034065: suma = 25 → 30 − 25 = 5 → el último dígito es 5. ✔
    verificador = (10 - suma % 10) % 10
    if verificador != int(cedula[9]):
        return False, "La cédula no es válida: el dígito verificador no coincide."
    return True, ""


def validar_nombre(texto: str, campo: str = "El nombre") -> tuple[bool, str]:
    """Nombres y apellidos: solo letras (con tildes y ñ), espacios y guiones."""
    # "campo" permite reutilizar la función: "Los nombres", "Los apellidos"...
    texto = (texto or "").strip()
    if not texto:
        return False, f"{campo} es obligatorio."
    if not PATRON_NOMBRE.fullmatch(texto):
        return False, f"{campo} solo puede contener letras y espacios (2 a 80 caracteres)."
    return True, ""


def validar_telefono(telefono: str) -> tuple[bool, str]:
    """Teléfono opcional: celular 09XXXXXXXX o convencional 0XXXXXXXX."""
    telefono = (telefono or "").strip()
    if not telefono:
        return True, ""  # es opcional: vacío también es válido
    # Celular: 09 + 8 dígitos (10 en total).
    # Convencional: 0 + código de provincia (2 a 7) + 7 dígitos (9 en total).
    if re.fullmatch(r"09\d{8}", telefono) or re.fullmatch(r"0[2-7]\d{7}", telefono):
        return True, ""
    return False, "El teléfono debe ser un celular (09XXXXXXXX) o convencional (0XXXXXXXX)."


def validar_periodo(periodo: str) -> tuple[bool, str]:
    """Período de facturación con formato AAAA-MM, no posterior al mes actual."""
    periodo = (periodo or "").strip()
    if not PATRON_PERIODO.fullmatch(periodo):
        return False, "El período debe tener el formato AAAA-MM (por ejemplo, 2026-11)."
    # "2026-11".split("-") → ["2026", "11"]; map(int, ...) los vuelve números.
    anio, mes = map(int, periodo.split("-"))
    hoy = date.today()
    # Python compara tuplas en orden: primero el año y, si empatan, el mes.
    if (anio, mes) > (hoy.year, hoy.month):
        return False, "No se puede registrar un período futuro."
    if anio < 2000:
        return False, "El año del período no es válido."
    return True, ""


def convertir_numero(texto: str, campo: str) -> tuple[float | None, str]:
    """Convierte texto a número aceptando coma o punto decimal."""
    # Muchos usuarios escriben "18,5" en lugar de "18.5": se aceptan ambos.
    texto = (texto or "").strip().replace(",", ".")
    if not texto:
        return None, f"{campo} es obligatorio."
    try:
        valor = float(texto)
    except ValueError:
        # float("abc") lanza ValueError: se convierte en un mensaje claro.
        return None, f"{campo} debe ser un número."
    if valor < 0:
        return None, f"{campo} no puede ser negativo."
    # Se devuelve con 2 decimales, igual que en la base de datos.
    return round(valor, 2), ""


def validar_lectura(anterior: float, actual: float) -> tuple[bool, str]:
    """RF05 / RNF05: la lectura actual no puede ser menor que la anterior."""
    # Un medidor de agua solo avanza. Si la nueva lectura es menor, casi
    # seguro el lector se equivocó al anotar (o el medidor fue cambiado).
    if actual < anterior:
        return False, (f"La lectura actual ({actual:.2f}) no puede ser menor que "
                       f"la lectura anterior ({anterior:.2f}). Verifique el medidor.")
    return True, ""


def validar_correo(correo: str) -> tuple[bool, str]:
    """Formato básico de correo para el inicio de sesión."""
    correo = (correo or "").strip()
    # Algo + @ + algo + . + algo, sin espacios. Ej.: tesorero@junta.ec
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", correo):
        return False, "Ingrese un correo electrónico válido."
    return True, ""
