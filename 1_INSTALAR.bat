@echo off
chcp 65001 >nul
REM ============================================================
REM 📁 RUTA : 1_INSTALAR.bat
REM 📌 ARCHIVO: 1_INSTALAR.bat
REM 📝 RESUMEN: Prepara MingaAgua en Windows: revisa Python, crea el
REM             entorno virtual .venv, instala las librerías de
REM             requirements.txt, crea el archivo .env (si no existe)
REM             y ejecuta las pruebas automáticas.
REM             Versión 2 (12/11/2026):
REM               · Prefiere Python 3.12 o 3.13 si están instalados
REM                 (las librerías tienen paquetes listos para esas versiones).
REM               · Si la carpeta .venv vino copiada de otra computadora
REM                 (error "did not find executable"), la borra y la crea de nuevo.
REM               · Mensajes de error más claros.
REM             (Sprint 4) Al final indica también 5_EJECUTAR_WEB.bat.
REM CÓMO SE EJECUTA: doble clic (solo la primera vez o al cambiar requirements.txt).
REM 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
REM ============================================================
title MingaAgua - Instalación
cd /d "%~dp0"

echo.
echo === 1/4  Buscando Python ===
set "PY="
REM Primero se busca 3.12 o 3.13; si no hay, cualquier Python 3 instalado.
where py >nul 2>nul && (py -3.12 -c "import sys" >nul 2>nul && set "PY=py -3.12")
if not defined PY (where py >nul 2>nul && (py -3.13 -c "import sys" >nul 2>nul && set "PY=py -3.13"))
if not defined PY (where py >nul 2>nul && set "PY=py -3")
if not defined PY (where python >nul 2>nul && set "PY=python")
if not defined PY (
    echo [ERROR] Python no está instalado.
    echo         Instale Python 3.12 desde https://www.python.org/downloads/ marcando "Add python.exe to PATH".
    pause
    exit /b 1
)
%PY% -c "import sys; print('Python', sys.version.split()[0]); sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo [ERROR] Se necesita Python 3.10 o superior. Instale Python 3.12.
    pause
    exit /b 1
)
%PY% -c "import sys; sys.exit(0 if sys.version_info < (3, 14) else 1)"
if errorlevel 1 (
    echo [AVISO] Esta versión de Python es muy nueva. Si la instalación falla,
    echo         instale Python 3.12 desde https://www.python.org/downloads/ y vuelva a ejecutar este archivo.
)

echo.
echo === 2/4  Creando el entorno virtual .venv ===
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -c "import sys" >nul 2>nul
    if errorlevel 1 (
        echo La carpeta .venv no sirve en esta computadora; se borra y se crea de nuevo.
        rmdir /s /q ".venv"
    ) else (
        echo El entorno virtual ya existe y funciona.
    )
)
if not exist ".venv\Scripts\python.exe" (
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
    echo Entorno virtual creado.
)

echo.
echo === 3/4  Instalando librerías (puede tardar unos minutos) ===
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] No se pudieron instalar las librerías.
    echo         1. Revise su conexión a internet.
    echo         2. Si arriba aparece "Failed building wheel" o "Rust", instale Python 3.12,
    echo            borre la carpeta .venv y vuelva a ejecutar este archivo.
    pause
    exit /b 1
)

echo.
echo === Archivo .env ===
if not exist ".env" (
    > ".env" echo # Claves de Supabase de MingaAgua. NO se sube a GitHub.
    >> ".env" echo # Pegue la clave pública: Supabase - Project Settings - API Keys - Publishable key o anon public.
    >> ".env" echo SUPABASE_URL=https://xokmzwvrgxhotdfcyzpf.supabase.co
    >> ".env" echo SUPABASE_ANON_KEY=
    >> ".env" echo NOMBRE_JUNTA=Junta Administradora de Agua Potable de Prueba
    echo Se creó el archivo .env. Falta pegar la clave en SUPABASE_ANON_KEY.
) else (
    echo El archivo .env ya existe; no se modifica.
)

echo.
echo === 4/4  Ejecutando las pruebas automáticas ===
".venv\Scripts\python.exe" -m pytest
if errorlevel 1 (
    echo [ERROR] Alguna prueba falló. Revise el detalle de arriba.
    pause
    exit /b 1
)

echo.
echo === Instalación correcta ===
echo Siguiente paso: ejecute 2_PROBAR_CONEXION.bat y luego 3_EJECUTAR_APP.bat
echo Versión web en el navegador: ejecute 5_EJECUTAR_WEB.bat
pause
