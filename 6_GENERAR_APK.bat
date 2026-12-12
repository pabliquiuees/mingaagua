@echo off
:: ============================================================
:: 📁 RUTA : 6_GENERAR_APK.bat
:: 📌 ARCHIVO: 6_GENERAR_APK.bat
:: 📝 RESUMEN: (Sprint 4, app de celular) Genera el instalador de Android
::             (MingaAgua.apk) con «flet build apk». La primera vez Flet
::             descarga Flutter, Java y el SDK de Android (varios GB, puede
::             tardar de 20 a 40 minutos); las siguientes veces es rápido.
::             Al terminar deja MingaAgua.apk en esta misma carpeta.
:: 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
::             Alvear Mora, Odeth Anai
::             Bejar Martillo, Daniel Fabricio
::             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
::             Quimi Cobos, Andrés Alberto
::             Zambrano Salazar, Lirys Nayely
:: ============================================================
chcp 65001 >nul
title MingaAgua - Generar APK para Android
cd /d "%~dp0"

echo.
echo === 1/5  Revisando la instalación ===
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Falta el entorno virtual. Ejecute primero 1_INSTALAR.bat
    pause
    exit /b 1
)
if not exist ".env" (
    echo [ERROR] Falta el archivo .env en esta carpeta. Sin él la app del celular
    echo         no puede conectarse a Supabase. Cópielo aquí y vuelva a intentar.
    pause
    exit /b 1
)
echo Entorno virtual y archivo .env encontrados.

echo.
echo === 2/5  Revisando el «Modo de desarrollador» de Windows ===
:: Flutter lo necesita en Windows para crear enlaces entre carpetas.
reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock" /v AllowDevelopmentWithoutDevLicense 2>nul | find "0x1" >nul
if errorlevel 1 (
    echo [AVISO] El Modo de desarrollador está apagado.
    echo         Se abrirá Configuración: active «Modo de desarrollador» y acepte.
    echo         Luego vuelva a esta ventana y pulse una tecla.
    start "" ms-settings:developers
    pause
) else (
    echo Modo de desarrollador activado.
)

echo.
echo === 3/5  Instalando la herramienta de Flet para compilar ===
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q flet-cli==1.0.5
if errorlevel 1 (
    echo [ERROR] No se pudo instalar flet-cli. Revise la conexión a internet.
    pause
    exit /b 1
)
echo flet-cli 1.0.5 listo.

echo.
echo === 4/5  Generando el APK (la primera vez tarda bastante) ===
echo No cierre esta ventana. Si pregunta algo, responda con y (sí).
".venv\Scripts\flet.exe" build apk -v
if errorlevel 1 (
    echo.
    echo [ERROR] La compilación falló. Copie las últimas líneas de esta ventana
    echo         y envíelas para revisarlas.
    pause
    exit /b 1
)

echo.
echo === 5/5  Copiando el instalador ===
set "APK="
for %%F in ("build\apk\*.apk") do set "APK=%%F"
if not defined APK (
    echo [ERROR] No se encontró el archivo .apk en build\apk
    pause
    exit /b 1
)
copy /y "%APK%" "MingaAgua.apk" >nul
echo.
echo ============================================================
echo  LISTO: %CD%\MingaAgua.apk
echo  Páselo al celular (cable USB, WhatsApp o Google Drive) e instálelo.
echo ============================================================
explorer /select,"%CD%\MingaAgua.apk"
pause
