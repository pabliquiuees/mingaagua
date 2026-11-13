@echo off
chcp 65001 >nul
REM ============================================================
REM 📁 RUTA : 3_EJECUTAR_APP.bat
REM 📌 ARCHIVO: 3_EJECUTAR_APP.bat
REM 📝 RESUMEN: Abre la aplicación MingaAgua (versión escritorio).
REM             La primera vez Flet descarga su visor; tarda un poco.
REM CÓMO SE EJECUTA: doble clic, después de 1_INSTALAR.bat.
REM 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
REM ============================================================
title MingaAgua
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Primero ejecute 1_INSTALAR.bat.
    pause
    exit /b 1
)
echo Abriendo MingaAgua... (no cierre esta ventana mientras use la aplicación)
".venv\Scripts\python.exe" main.py
if errorlevel 1 (
    echo.
    echo [ERROR] La aplicación se cerró con un error. Revise logs\mingaagua.log
    pause
)
