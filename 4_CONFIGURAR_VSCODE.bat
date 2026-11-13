@echo off
chcp 65001 >nul
REM ============================================================
REM 📁 RUTA : 4_CONFIGURAR_VSCODE.bat
REM 📌 ARCHIVO: 4_CONFIGURAR_VSCODE.bat
REM 📝 RESUMEN: Copia la configuración de VS Code (carpeta
REM             configuracion_vscode) a .vscode: usar el Python de .venv,
REM             ejecutar la app con F5 y ver las pruebas en el panel.
REM CÓMO SE EJECUTA: doble clic, una sola vez.
REM 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
REM ============================================================
title MingaAgua - Configurar VS Code
cd /d "%~dp0"
if not exist "configuracion_vscode\settings.json" (
    echo [ERROR] No se encuentra la carpeta configuracion_vscode.
    pause
    exit /b 1
)
if not exist ".vscode" mkdir ".vscode"
copy /Y "configuracion_vscode\settings.json"   ".vscode\settings.json"   >nul
copy /Y "configuracion_vscode\launch.json"     ".vscode\launch.json"     >nul
copy /Y "configuracion_vscode\extensions.json" ".vscode\extensions.json" >nul
echo [OK] VS Code configurado. Abra la carpeta C:\UEES\mingaagua en VS Code.
pause
