# ============================================================
# 📁 RUTA : probar_conexion.py
# 📌 ARCHIVO: probar_conexion.py
# 📝 RESUMEN: Diagnóstico antes de abrir la aplicación. Revisa la versión
#             de Python, las librerías, el archivo .env, la conexión con
#             Supabase y, si se desea, el inicio de sesión de un usuario
#             con su rol. Dice exactamente qué falta y cómo arreglarlo.
# CÓMO SE EJECUTA: doble clic en 2_PROBAR_CONEXION.bat
#                  (o:  python probar_conexion.py)
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# Cada paso imprime [OK] o [ERROR] con la causa. Si un paso falla, los
# siguientes no se ejecutan, porque dependen de él.
# Este archivo NO modifica la base de datos: solo lee.
# ============================================================

import sys
from getpass import getpass   # pide la contraseña sin mostrarla en pantalla


def ok(texto: str) -> None:
    print(f"  [OK]    {texto}")


def fallo(texto: str, solucion: str) -> None:
    print(f"  [ERROR] {texto}")
    print(f"          Solución: {solucion}")
    print("\nDiagnóstico detenido. Corrija el error y vuelva a ejecutar esta prueba.")
    sys.exit(1)


def main() -> None:
    print("\n=== Diagnóstico de MingaAgua ===\n")

    # 1. Versión de Python: Flet 1.0 necesita 3.10 o superior.
    v = sys.version_info
    if v < (3, 10):
        fallo(f"Python {v.major}.{v.minor} es muy antiguo.",
              "Instale Python 3.12 desde https://www.python.org/downloads/ y ejecute de nuevo 1_INSTALAR.bat.")
    ok(f"Python {v.major}.{v.minor}.{v.micro}")

    # 2. Librerías instaladas (requirements.txt).
    for modulo, paquete in (("supabase", "supabase"), ("flet", "flet"),
                            ("fpdf", "fpdf2"), ("dotenv", "python-dotenv")):
        try:
            __import__(modulo)
        except ImportError:
            fallo(f"Falta la librería {paquete}.", "Ejecute 1_INSTALAR.bat.")
    ok("Librerías instaladas (supabase, flet, fpdf2, python-dotenv)")

    # 3. Archivo .env completo.
    from src import config
    if not (config.RAIZ_PROYECTO / ".env").exists():
        fallo("No existe el archivo .env.", "Copie .env.example como .env y complete los datos de Supabase.")
    problemas = config.verificar_configuracion()
    if problemas:
        fallo(" ".join(problemas),
              "Abra el archivo .env con el Bloc de notas y pegue la clave de "
              "Supabase → Project Settings → API Keys (Publishable key o anon public).")
    ok(f"Archivo .env completo (proyecto {config.SUPABASE_URL})")

    # 4. Conexión con Supabase. Sin iniciar sesión, la seguridad RLS no
    #    deja ver ninguna fila: recibir una lista vacía SIN error confirma
    #    que la URL y la clave son correctas y que RLS está activo.
    from src.conexion import obtener_cliente
    try:
        filas = obtener_cliente().table("socios").select("id").limit(1).execute().data
    except Exception as e:  # noqa: BLE001
        texto = str(e)
        if "Invalid API key" in texto or "401" in texto:
            fallo("Supabase rechazó la clave.", "Revise que SUPABASE_ANON_KEY sea la clave pública (no la secreta).")
        if "relation" in texto and "does not exist" in texto or "PGRST205" in texto:
            fallo("No existe la tabla socios.", "Ejecute database/01_tablas.sql en Supabase → SQL Editor.")
        fallo(f"No se pudo conectar: {texto[:200]}", "Revise su internet y la SUPABASE_URL del archivo .env.")
    if filas:
        print("  [AVISO] Se pudieron leer socios SIN iniciar sesión: falta la seguridad RLS.")
        print("          Solución: ejecute database/02_politicas_rls.sql en Supabase → SQL Editor.")
    else:
        ok("Conexión con Supabase correcta y datos protegidos por RLS")

    # 5. Prueba opcional de inicio de sesión y permisos del rol.
    print("\n¿Desea probar el inicio de sesión de un usuario? (Enter para omitir)")
    correo = input("  Correo: ").strip()
    if correo:
        contrasena = getpass("  Contraseña (no se mostrará): ")
        from src.login.servicio_auth import ErrorAutenticacion, cerrar_sesion, iniciar_sesion
        try:
            usuario = iniciar_sesion(correo, contrasena)
        except ErrorAutenticacion as e:
            fallo(str(e), "Revise el correo y la contraseña en Supabase → Authentication → Users "
                          "(el usuario debe tener «Auto Confirm User»).")
        ok(f"Sesión iniciada: {usuario.nombres} — rol «{usuario.rol}»")
        cliente = obtener_cliente()
        socios = cliente.table("socios").select("id").execute().data
        tarifas = cliente.table("tarifas").select("id").eq("activa", True).execute().data
        ok(f"Con este rol se ven {len(socios)} socios y {len(tarifas)} tarifa(s) activa(s)")
        if usuario.rol == "lector" and correo.split("@")[0] in ("admin", "tesorero"):
            print("  [AVISO] Este usuario todavía tiene rol «lector».")
            print("          Asígnele su rol con el último paso de database/03_datos_prueba.sql.")
        cerrar_sesion()

    print("\n=== Todo listo: ejecute 3_EJECUTAR_APP.bat para abrir MingaAgua ===\n")


if __name__ == "__main__":
    main()
