<!--
📁 RUTA : README.md  (en el repositorio; se entrega como README_REPO.md)
📌 ARCHIVO: README.md
📝 RESUMEN: Presentación del repositorio de MingaAgua: estado por sprint,
            instalación, estructura, base de datos, pruebas y forma de trabajo.
👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
            Alvear Mora, Odeth Anai
            Bejar Martillo, Daniel Fabricio
            Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
            Quimi Cobos, Andrés Alberto
            Zambrano Salazar, Lirys Nayely
-->

# 💧 MingaAgua

Sistema de gestión para Juntas Administradoras de Agua Potable rurales del Ecuador.
Aplicación en **Python** con interfaz **Flet** (escritorio, tablet y celular) y base de datos en la nube **Supabase (PostgreSQL)**.

Proyecto de **Ingeniería de Software II** — Universidad de Especialidades Espíritu Santo (UEES).
Docente: Ing. García Velasquez Victoria De Lourdes.

| Integrante | Rol Scrum |
|---|---|
| Alvear Mora, Odeth Anai | Equipo de desarrollo |
| Bejar Martillo, Daniel Fabricio | Equipo de desarrollo |
| Quichimbo Collaguazo, Pablo Gonzalo | Scrum Master y equipo de desarrollo |
| Quimi Cobos, Andrés Alberto | Equipo de desarrollo |
| Zambrano Salazar, Lirys Nayely | Equipo de desarrollo |

## Estado del proyecto por sprint

| Sprint | Fechas | Objetivo | Estado |
|---|---|---|---|
| 1 | 2 al 8 nov 2026 | Documento Visión y Jira | ✅ Terminado |
| 2 | 9 al 15 nov 2026 | Diseño, repositorio, base de datos y **HU01 Inicio de sesión por rol** | ✅ En este repositorio |
| 3 | 16 al 29 nov 2026 | Matrices de gestión y BPMN · HU02 Socios · HU03 Medidores · HU04 Lecturas | ⏳ Planificado |
| 4 | 30 nov al 13 dic 2026 | HU05 Tarifa · HU06 Cobros · HU07 Reportes PDF · entrega final | ⏳ Planificado |

En el menú de la aplicación, los módulos de sprints futuros muestran en qué sprint se desarrollan.

## Instalación rápida en Windows

1. Doble clic en **`1_INSTALAR.bat`**: revisa Python, crea `.venv`, instala las librerías y corre las pruebas.
2. Abra **`.env`** con el Bloc de notas y pegue la URL y la clave **pública** de Supabase (la pide al Scrum Master por privado, nunca en el grupo).
3. Doble clic en **`2_PROBAR_CONEXION.bat`**: confirma la conexión.
4. Doble clic en **`3_EJECUTAR_APP.bat`**: abre MingaAgua.
5. (Sprint 4) Doble clic en **`5_EJECUTAR_WEB.bat`**: abre MingaAgua como página web en el navegador (http://localhost:8550).

Requisitos: Python 3.12 o superior e internet.

## Estructura

```
mingaagua/
├── database/
│   ├── 01_tablas.sql          # 6 tablas, restricciones, índices y disparador de perfiles
│   ├── 02_politicas_rls.sql   # 14 políticas de seguridad por fila según el rol
│   └── 03_datos_prueba.sql    # tarifa, socios y medidores de prueba
├── src/
│   ├── main.py                # arranque: inicio de sesión ↔ pantalla principal
│   ├── config.py              # lee el archivo .env
│   ├── conexion.py            # cliente único de Supabase
│   ├── sesion.py              # usuario conectado y permisos por rol
│   ├── app_principal.py       # menú adaptable por rol
│   ├── login/                 # HU01: servicio de autenticación y pantalla de ingreso
│   └── utils/                 # validación de cédula, cálculos, mensajes y componentes
├── tests/                     # pruebas automáticas con pytest
├── assets/                    # logo e ícono
├── requirements.txt
├── .env.example               # plantilla de configuración (sin claves)
└── pytest.ini
```

Arquitectura en tres capas: **presentación** (Flet) → **lógica de negocio** (servicios y utils) → **acceso a datos** (supabase-py).

## Base de datos

En Supabase → **SQL Editor**, ejecutar en este orden:

1. `database/01_tablas.sql`
2. `database/02_politicas_rls.sql`
3. `database/03_datos_prueba.sql`

Los usuarios los crea el administrador en **Authentication → Users**; el registro libre está desactivado.

## Pruebas

```
pytest
```

44 pruebas de validación de cédula, datos y cálculos de consumo y planilla. No necesitan internet.

## Forma de trabajo

- `main`: versión estable; solo se actualiza después de revisar el cambio.
- Una rama por historia: `feature/HU02-registro-socios`.
- Mensajes de cambio con la clave de Jira: `SCRUM-14 valida dígito verificador de la cédula`.
- Nunca subir `.env` ni claves: `.gitignore` ya lo impide.

Gestión Scrum en Jira: espacio **MingaAgua**.
