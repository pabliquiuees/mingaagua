@echo off
chcp 65001 >nul
REM ============================================================
REM 📁 RUTA : 2_PROBAR_CONEXION.bat
REM 📌 ARCHIVO: 2_PROBAR_CONEXION.bat
REM 📝 RESUMEN: Ejecuta probar_conexion.py: revisa el archivo .env, la
REM             conexión con Supabase y (opcional) el ingreso de un usuario.
REM CÓMO SE EJECUTA: doble clic, después de 1_INSTALAR.bat.
REM 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
REM ============================================================
title MingaAgua - Probar conexión
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Primero ejecute 1_INSTALAR.bat.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" probar_conexion.py
pause
