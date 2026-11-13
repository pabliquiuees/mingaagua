-- ============================================================
-- 📁 RUTA : database/01_tablas.sql
-- 📌 ARCHIVO: 01_tablas.sql
-- 📝 RESUMEN: Crea las 6 tablas de MingaAgua en Supabase (PostgreSQL):
--             perfiles, socios, medidores, tarifas, lecturas y planillas,
--             con sus llaves, restricciones de integridad y el disparador
--             que crea el perfil de cada usuario nuevo de Supabase Auth.
-- DÓNDE SE EJECUTA: Supabase → SQL Editor → New query → pegar → Run.
-- ORDEN: 1.º este archivo, 2.º 02_politicas_rls.sql, 3.º 03_datos_prueba.sql
-- 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
--             Alvear Mora, Odeth Anai
--             Bejar Martillo, Daniel Fabricio
--             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
--             Quimi Cobos, Andrés Alberto
--             Zambrano Salazar, Lirys Nayely
-- ============================================================
--
-- ¿CÓMO SE RELACIONAN LAS TABLAS? (modelo del Documento Visión, Figura 3)
--
--   auth.users (Supabase) 1 ── 1 perfiles      → quién usa el sistema y su rol
--   socios               1 ── N medidores      → una familia puede tener varios medidores
--   medidores            1 ── N lecturas       → una lectura por mes de cada medidor
--   lecturas             1 ── 1 planillas      → cada lectura genera una planilla a cobrar
--   tarifas              1 ── N planillas      → la planilla guarda con qué tarifa se calculó
--
-- IDEA CLAVE: las reglas importantes (cédula de 10 dígitos, lectura que no
-- baja, una lectura por mes, una sola tarifa activa, pago con fecha) se
-- validan AQUÍ en la base de datos, no solo en Python. Así, aunque alguien
-- se salte la aplicación, la base nunca guarda datos incorrectos (RNF05).
--
-- "create table if not exists" permite ejecutar el archivo dos veces sin
-- error: si la tabla ya existe, simplemente no la vuelve a crear.
-- ============================================================

-- ------------------------------------------------------------
-- 1. PERFILES: datos y rol de cada usuario de Supabase Auth
-- ------------------------------------------------------------
-- Supabase guarda el correo y la contraseña (cifrada) en su tabla interna
-- auth.users. Nosotros solo guardamos lo que le falta: el nombre visible,
-- el rol dentro de la junta y si el usuario está activo.
create table if not exists public.perfiles (
    -- Mismo identificador (uuid) que el usuario de Supabase Auth.
    -- "on delete cascade": si se borra el usuario, se borra su perfil.
    id       uuid primary key references auth.users (id) on delete cascade,
    nombres  text not null,                 -- nombre que se muestra en el menú
    correo   text,                          -- copia del correo, para listados
    -- El rol decide qué módulos ve el usuario (RF01). Solo hay tres valores
    -- posibles; cualquier otro texto lo rechaza el "check".
    rol      text not null default 'lector'
             check (rol in ('administrador', 'tesorero', 'lector')),
    activo   boolean not null default true  -- false = no puede ingresar
);

-- ------------------------------------------------------------
-- 2. SOCIOS: familias o personas abonadas al servicio de agua
-- ------------------------------------------------------------
create table if not exists public.socios (
    -- Número automático (1, 2, 3…) generado por la base.
    id              bigint generated always as identity primary key,
    -- Cédula ecuatoriana: exactamente 10 números y sin repetirse (RF03).
    -- El dígito verificador se valida en Python (src/utils/validaciones.py).
    cedula          char(10) not null unique
                    check (cedula ~ '^[0-9]{10}$'),
    nombres         text not null,
    apellidos       text not null,
    telefono        text,                    -- opcional
    sector          text,                    -- barrio o sector de la comunidad
    -- Los socios no se borran (perderíamos su historial): se desactivan.
    estado          text not null default 'activo'
                    check (estado in ('activo', 'inactivo')),
    fecha_registro  timestamptz not null default now()   -- fecha y hora de alta
);

-- ------------------------------------------------------------
-- 3. MEDIDORES: un socio tiene uno o más medidores
-- ------------------------------------------------------------
create table if not exists public.medidores (
    id                 bigint generated always as identity primary key,
    -- Llave foránea: el medidor siempre pertenece a un socio que existe.
    socio_id           bigint not null references public.socios (id),
    numero             text not null unique,     -- número del medidor, no se repite (RF04)
    fecha_instalacion  date not null default current_date,
    -- "retirado" = ya no se le toman lecturas, pero se conserva su historial.
    estado             text not null default 'activo'
                       check (estado in ('activo', 'retirado'))
);

-- ------------------------------------------------------------
-- 4. TARIFAS: valores aprobados por la asamblea
-- ------------------------------------------------------------
-- Fórmula de la planilla (RF06):
--   valor = valor_base + máx(0, consumo − m3_incluidos) × valor_m3_adicional
-- Ejemplo: 3.00 USD con 10 m³ incluidos y 0.25 por m³ extra; si consume 18 m³
--          paga 3.00 + 8 × 0.25 = 5.00 USD.
create table if not exists public.tarifas (
    id                  bigint generated always as identity primary key,
    -- numeric(10,2) = número exacto con 2 decimales (ideal para dinero).
    valor_base          numeric(10,2) not null check (valor_base >= 0),
    m3_incluidos        numeric(10,2) not null check (m3_incluidos >= 0),
    valor_m3_adicional  numeric(10,2) not null check (valor_m3_adicional >= 0),
    vigente_desde       date not null default current_date,
    activa              boolean not null default false
);

-- Solo puede existir UNA tarifa activa a la vez.
-- Es un índice único "parcial": solo mira las filas donde activa = true,
-- por eso puede haber muchas tarifas históricas (false) pero una sola true.
create unique index if not exists ux_tarifas_una_activa
    on public.tarifas (activa) where activa;

-- ------------------------------------------------------------
-- 5. LECTURAS: una lectura por medidor y por mes
-- ------------------------------------------------------------
create table if not exists public.lecturas (
    id                bigint generated always as identity primary key,
    medidor_id        bigint not null references public.medidores (id),
    -- Período con formato AAAA-MM (por ejemplo 2026-11). La expresión regular
    -- obliga a que el mes esté entre 01 y 12.
    periodo           char(7) not null check (periodo ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'),
    lectura_anterior  numeric(12,2) not null check (lectura_anterior >= 0),
    lectura_actual    numeric(12,2) not null,
    consumo_m3        numeric(12,2) not null,
    registrado_por    uuid references public.perfiles (id),   -- qué usuario la tomó
    fecha_registro    timestamptz not null default now(),
    -- Regla HU04: no se puede registrar dos veces el mismo medidor en el mismo mes.
    constraint uq_lectura_medidor_periodo unique (medidor_id, periodo),
    -- Regla HU04: el medidor nunca retrocede; la lectura actual no puede ser menor.
    constraint ck_lectura_no_menor check (lectura_actual >= lectura_anterior),
    -- El consumo guardado siempre debe ser la resta exacta (evita datos alterados).
    constraint ck_consumo_correcto check (consumo_m3 = lectura_actual - lectura_anterior)
);

-- ------------------------------------------------------------
-- 6. PLANILLAS: valor a pagar de cada lectura
-- ------------------------------------------------------------
create table if not exists public.planillas (
    id           bigint generated always as identity primary key,
    -- "unique": una lectura tiene una sola planilla.
    -- "on delete cascade": si se borra la lectura, se borra su planilla.
    lectura_id   bigint not null unique references public.lecturas (id) on delete cascade,
    -- Se guarda la tarifa usada: si mañana cambia la tarifa, esta planilla
    -- conserva su valor original (HU05, criterio 2).
    tarifa_id    bigint not null references public.tarifas (id),
    valor_total  numeric(10,2) not null check (valor_total >= 0),
    estado       text not null default 'Pendiente'
                 check (estado in ('Pendiente', 'Pagado')),
    fecha_pago   timestamptz,                               -- vacía mientras está pendiente
    cobrado_por  uuid references public.perfiles (id),      -- qué tesorero cobró
    -- Coherencia del pago: pendiente → sin fecha; pagado → con fecha (HU06).
    constraint ck_pago_completo check (
        (estado = 'Pendiente' and fecha_pago is null)
        or (estado = 'Pagado' and fecha_pago is not null)
    )
);

-- ------------------------------------------------------------
-- Índices para las búsquedas más frecuentes
-- ------------------------------------------------------------
-- Un índice es como el índice de un libro: permite encontrar filas rápido
-- sin recorrer toda la tabla. Ayuda a cumplir RNF02 (respuesta < 3 s).
create index if not exists ix_medidores_socio   on public.medidores (socio_id);            -- medidores de un socio
create index if not exists ix_lecturas_medidor  on public.lecturas (medidor_id, periodo desc); -- última lectura del medidor
create index if not exists ix_planillas_estado  on public.planillas (estado);              -- pendientes / pagadas

-- ------------------------------------------------------------
-- Disparador: al crear un usuario en Supabase Auth se crea su
-- perfil con rol 'lector'. El administrador cambia el rol después.
-- ------------------------------------------------------------
-- Un disparador (trigger) es código que la base ejecuta sola cuando pasa
-- algo; aquí, cada vez que se inserta un usuario nuevo en auth.users.
-- "security definer" hace que la función corra con permisos del dueño,
-- porque el usuario recién creado todavía no tiene permisos propios.
create or replace function public.crear_perfil_usuario()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
    insert into public.perfiles (id, nombres, correo, rol)
    values (
        new.id,                       -- "new" es la fila del usuario recién creado
        -- Si al crear el usuario se envió un nombre, se usa; si no, se toma
        -- la parte del correo antes de la @ (ej.: tesorero@junta.ec → tesorero).
        coalesce(new.raw_user_meta_data ->> 'nombres', split_part(new.email, '@', 1)),
        new.email,
        'lector'                      -- rol mínimo por seguridad
    )
    on conflict (id) do nothing;      -- si el perfil ya existía, no hace nada
    return new;
end;
$$;

-- Se borra y vuelve a crear el disparador para poder ejecutar el archivo
-- varias veces sin error.
drop trigger if exists trg_crear_perfil_usuario on auth.users;
create trigger trg_crear_perfil_usuario
    after insert on auth.users
    for each row execute function public.crear_perfil_usuario();
