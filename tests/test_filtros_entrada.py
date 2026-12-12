# ============================================================
# 📁 RUTA : tests/test_filtros_entrada.py
# 📌 ARCHIVO: test_filtros_entrada.py
# 📝 RESUMEN: Pruebas automáticas de los filtros de entrada (Sprint 4).
#             Simulan lo que hace Flet al escribir o pegar texto en un
#             campo: solo quedan los caracteres que permite el filtro.
#             Ejemplo: en la cédula, «17a1-0034065» queda «1710034065».
#             (Corrección) Se prueba también limpiar_entrada(), el filtro real
#             que usa la pantalla en cada tecla, con los casos que se
#             detectaron al probar en Windows («17jkllhggd», «09456kkjlj»)
#             y el correo convertido a minúsculas.
#             (Corrección del celular) Se simula la app de Android: sin los
#             formateadores de Flutter, el filtro y el largo los aplica
#             limpiar_entrada, también en la contraseña.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# CÓMO SE EJECUTA (CMD normal, sin administrador):
#   cd C:\UEES\mingaagua-repo
#   .venv\Scripts\python.exe -m pytest tests\test_filtros_entrada.py -v

import re

import pytest

from src.utils.ui import FILTROS, campo, limpiar_entrada


def aplicar(tipo: str, texto: str, max_largo: int | None = None) -> str:
    # Igual que Flet: se conservan solo los caracteres que coinciden con el
    # patrón del filtro y, si hay límite, se corta al máximo de caracteres.
    limpio = "".join(c for c in texto if re.fullmatch(FILTROS[tipo], c))
    return limpio[:max_largo] if max_largo else limpio


@pytest.mark.parametrize("tipo, entrada, esperado", [
    ("digitos", "1710034065", "1710034065"),          # cédula correcta: no cambia
    ("digitos", "17a1-0034065", "1710034065"),        # letras y guion se descartan
    ("digitos", "09 9123 4567", "0991234567"),        # teléfono pegado con espacios
    ("letras", "María José", "María José"),           # tildes y espacios permitidos
    ("letras", "Peña123", "Peña"),                    # números no se permiten
    ("letras", "Luis@#", "Luis"),                     # símbolos no se permiten
    ("texto", "Barrio Central, Mz. 4 #12", "Barrio Central, Mz. 4 #12"),
    ("codigo", "MED-0001", "MED-0001"),
    ("codigo", "MED 0001!", "MED0001"),               # espacio y signo se descartan
    ("periodo", "2026-11", "2026-11"),
    ("periodo", "2026/11a", "202611"),
    ("decimal", "125.50", "125.50"),
    ("decimal", "12a5,5", "125,5"),                   # se acepta coma decimal
    ("correo", "admin @minga.ec", "admin@minga.ec"),  # sin espacios
    ("busqueda", "1710*Guamán", "1710Guamán"),
])
def test_filtro_descarta_caracteres_no_permitidos(tipo, entrada, esperado):
    assert aplicar(tipo, entrada) == esperado


def test_cedula_maximo_diez_digitos():
    assert aplicar("digitos", "171003406599", max_largo=10) == "1710034065"


def test_campo_cedula_tiene_filtro_y_limite():
    # El campo real de la pantalla queda configurado con el filtro de dígitos.
    c = campo("Cédula *", filtro="digitos", max_largo=10)
    assert c.input_filter.regex_string == FILTROS["digitos"]
    assert c.input_filter.allow is True
    assert c.max_length == 10


def test_campo_sin_filtro_no_restringe():
    c = campo("Observación")
    assert c.input_filter is None and c.max_length is None


# ---------------- Filtro real de la pantalla: limpiar_entrada ----------------
@pytest.mark.parametrize("tipo, entrada, maximo, esperado", [
    ("digitos", "17jkllhggd", 10, "17"),             # cédula: caso visto en Windows
    ("digitos", "09456kkjlj", 10, "09456"),          # teléfono: caso visto en Windows
    ("digitos", "09 9123-4567", 10, "0991234567"),   # espacios y guion no entran
    ("digitos", "171003406599", 10, "1710034065"),   # máximo 10 dígitos
    ("letras", "María2 José!", 80, "María José"),
    ("correo", "Admin @Junta.EC", 100, "admin@junta.ec"),  # siempre minúsculas
    ("correo", "TESORERO@MINGA.EC", 100, "tesorero@minga.ec"),
    ("codigo", "med 0001", 30, "MED0001"),           # medidor siempre en mayúsculas
    ("periodo", "2026/12x", 7, "202612"),
    ("decimal", "12a5.5", 10, "125.5"),
])
def test_limpiar_entrada(tipo, entrada, maximo, esperado):
    assert limpiar_entrada(tipo, entrada, maximo) == esperado


def test_campo_con_filtro_limpia_en_cada_cambio():
    # El campo de cédula tiene un manejador on_change que aplica el filtro.
    c = campo("Cédula *", filtro="digitos", max_largo=10)
    assert c.on_change is not None


class _Evento:
    # Simula el evento que Flet envía al escribir en el campo.
    def __init__(self, control):
        self.control = control


def test_manejador_on_change_quita_letras():
    c = campo("Cédula *", filtro="digitos", max_largo=10)
    c.update = lambda: None          # en la prueba no hay ventana que actualizar
    c.value = "17jkllhggd"
    c.on_change(_Evento(c))
    assert c.value == "17"


def test_manejador_on_change_correo_minusculas():
    c = campo("Correo electrónico", filtro="correo", max_largo=100)
    c.update = lambda: None
    c.value = "Pablo@UEES.edu.EC"
    c.on_change(_Evento(c))
    assert c.value == "pablo@uees.edu.ec"


# ---------------- (Corrección del celular) App de Android ----------------
def _campo_en_celular(monkeypatch, *args, **kwargs):
    # Simula que la app corre instalada en Android (ver ui.ES_MOVIL_APP).
    from src.utils import ui
    monkeypatch.setattr(ui, "ES_MOVIL_APP", True)
    return ui.campo(*args, **kwargs)


def test_celular_sin_formateadores_de_flutter(monkeypatch):
    c = _campo_en_celular(monkeypatch, "Nombres *", filtro="letras", max_largo=80)
    assert c.input_filter is None and c.max_length is None
    assert c.autocorrect is False and c.enable_suggestions is False
    assert c.on_change is not None


def test_celular_filtra_y_corta_en_python(monkeypatch):
    c = _campo_en_celular(monkeypatch, "Cédula *", filtro="digitos", max_largo=10)
    c.update = lambda: None
    c.value = "17jkl0034065999"
    c.on_change(_Evento(c))
    assert c.value == "1700340659"


def test_celular_contrasena_respeta_largo(monkeypatch):
    c = _campo_en_celular(monkeypatch, "Contraseña", clave=True, max_largo=64)
    c.update = lambda: None
    c.value = "x" * 70
    c.on_change(_Evento(c))
    assert c.value == "x" * 64


def test_computadora_mantiene_configuracion(monkeypatch):
    from src.utils import ui
    monkeypatch.setattr(ui, "ES_MOVIL_APP", False)
    c = ui.campo("Cédula *", filtro="digitos", max_largo=10)
    assert c.max_length == 10 and c.input_filter is not None
    assert c.autocorrect is True
