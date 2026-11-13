# ============================================================
# 📁 RUTA : src/__init__.py
# 📌 ARCHIVO: __init__.py
# 📝 RESUMEN: Marca la carpeta "src" como paquete de Python (aplicación MingaAgua).
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿QUÉ ES UN __init__.py?
# Un archivo (puede estar vacío) que convierte una carpeta en un "paquete"
# de Python. Gracias a él se puede escribir:  from src import config
#
# CONTENIDO DE src/ (el código de la aplicación):
#   main.py ........... arranque: ingreso ↔ pantalla principal
#   config.py ......... lee el archivo .env y datos del proyecto
#   conexion.py ....... cliente único de Supabase
#   sesion.py ......... usuario conectado y permisos por rol
#   app_principal.py .. menú adaptable por rol
#   login/ socios/ lecturas/ cobros/ reportes/ ... un módulo por requisito
#   utils/ ............ funciones compartidas por todos los módulos
# ============================================================
