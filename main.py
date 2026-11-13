# ============================================================
# 📁 RUTA : main.py
# 📌 ARCHIVO: main.py
# 📝 RESUMEN: Lanzador de MingaAgua en la raíz del proyecto. Flet busca
#             este archivo para ejecutar y empaquetar la aplicación.
#   Escritorio ................... python main.py
#   Probar en celular/tablet ..... flet run --android   (o --ios)
#   Instalador Android (.apk) .... flet build apk
#   Instalador Windows (.exe) .... flet build windows
# La carpeta assets/ tiene el logo; assets/icon.png es el ícono de la app
# en el celular, la tablet y Windows al generar los instaladores.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿POR QUÉ HAY DOS main.py?
# · Este (en la raíz) es solo el "botón de encendido": Flet lo busca por
#   nombre para ejecutar la app y para crear los instaladores.
# · src/main.py tiene la lógica real de arranque (qué pantalla mostrar).
# Separarlos mantiene la raíz limpia y todo el código dentro de src/.
# ============================================================

from pathlib import Path

import flet as ft

from src.main import main   # función que arma la aplicación

if __name__ == "__main__":
    # ft.run abre la ventana y llama a main(page).
    # assets_dir indica dónde están las imágenes (logo e ícono); se calcula
    # a partir de la ubicación de este archivo para que funcione desde
    # cualquier carpeta.
    ft.run(main, assets_dir=str(Path(__file__).resolve().parent / "assets"))
