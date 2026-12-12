@echo off
chcp 65001 >nul
REM ============================================================
REM 📁 RUTA : 5_EJECUTAR_WEB.bat
REM 📌 ARCHIVO: 5_EJECUTAR_WEB.bat
REM 📝 RESUMEN: (Sprint 4) Abre MingaAgua como PÁGINA WEB en el navegador
REM             (http://localhost:8550). Sirve para probar la versión que
REM             se publicará con un enlace. Usa el mismo .env.
REM CÓMO SE EJECUTA: doble clic, después de 1_INSTALAR.bat.
REM             Para cerrar la versión web: cierre esta ventana negra.
REM 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
REM ============================================================
title MingaAgua - Versión web
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Primero ejecute 1_INSTALAR.bat.
    pause
    exit /b 1
)
REM Si falta flet-web (instalación hecha antes del Sprint 4), se instala aquí.
".venv\Scripts\python.exe" -c "import flet_web" >nul 2>nul
if errorlevel 1 (
    echo Instalando lo necesario para la versión web...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
)
echo Abriendo MingaAgua en el navegador: http://localhost:8550
echo (no cierre esta ventana mientras use la aplicación)
REM Se abre el navegador unos segundos después, cuando el servidor ya arrancó.
start "" cmd /c "timeout /t 5 >nul & start http://localhost:8550"
".venv\Scripts\python.exe" web.py
if errorlevel 1 (
    echo.
    echo [ERROR] La versión web se cerró con un error. Revise logs\mingaagua.log
    pause
)
