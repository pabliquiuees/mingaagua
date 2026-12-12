# ============================================================
# 📁 RUTA : web.py
# 📌 ARCHIVO: web.py
# 📝 RESUMEN: (Sprint 4) Arranca MingaAgua como PÁGINA WEB, para que
#             cualquier persona con el enlace la abra desde el navegador
#             (computador, tablet o celular) sin instalar nada.
#   En el servidor (Render) ....... python web.py
#   Probar en su computador ....... python web.py   y abrir http://localhost:8550
# El mismo código de src/ sirve para escritorio (main.py) y para la web.
# 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
#             Alvear Mora, Odeth Anai
#             Bejar Martillo, Daniel Fabricio
#             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
#             Quimi Cobos, Andrés Alberto
#             Zambrano Salazar, Lirys Nayely
# ============================================================
#
# ¿EN QUÉ SE DIFERENCIA DE main.py?
# · main.py abre una VENTANA en el computador de quien lo ejecuta.
# · web.py levanta un SERVIDOR: Flet dibuja la aplicación en el navegador
#   de cada visitante, y la lógica en Python corre en el servidor.
#
# SEGURIDAD
# · Las claves de Supabase NO están en el código ni en GitHub: en el
#   servidor se cargan como variables de entorno (SUPABASE_URL y
#   SUPABASE_ANON_KEY) desde el panel del hosting.
# · MINGAAGUA_WEB=1 activa el modo web: cada navegador tiene su propia
#   sesión y su propio cliente de Supabase (ver src/sesion.py y
#   src/conexion.py), así un usuario nunca ve la sesión de otro.
# · Las políticas RLS de la base siguen siendo la seguridad real.
# ============================================================

import os
from pathlib import Path

# Debe ir ANTES de importar src: activa el modo web (sesiones por navegador).
os.environ["MINGAAGUA_WEB"] = "1"

import flet as ft  # noqa: E402

from src.main import main  # noqa: E402  función que arma la aplicación

RAIZ = Path(__file__).resolve().parent

if __name__ == "__main__":
    # El hosting indica el puerto en la variable PORT; en el computador se
    # usa 8550. host="0.0.0.0" permite recibir visitas desde internet.
    ft.run(
        main,
        view=ft.AppView.WEB_BROWSER,
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8550")),
        assets_dir=str(RAIZ / "assets"),
    )
