-- ============================================================
-- 📁 RUTA : database/02_politicas_rls.sql
-- 📌 ARCHIVO: 02_politicas_rls.sql
-- 📝 RESUMEN: Activa la seguridad por fila (RLS) en las 6 tablas y define
--             qué puede hacer cada rol: solo usuarios autenticados y activos
--             leen datos; cada rol escribe únicamente en lo que le corresponde.
-- DÓNDE SE EJECUTA: Supabase → SQL Editor → New query → pegar → Run.
-- ORDEN: ejecutar DESPUÉS de 01_tablas.sql
-- 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
--             Alvear Mora, Odeth Anai
--             Bejar Martillo, Daniel Fabricio
--             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
--             Quimi Cobos, Andrés Alberto
--             Zambrano Salazar, Lirys Nayely
-- ============================================================
--
-- ¿QUÉ ES RLS (Row Level Security / seguridad por fila)?
-- La aplicación se conecta a Supabase con una clave PÚBLICA ("anon").
-- Esa clave por sí sola no da acceso a nada: con RLS activado, PostgreSQL
-- revisa en cada consulta QUIÉN es el usuario (auth.uid()) y aplica las
-- "políticas" de abajo. Si ninguna política lo permite, la consulta no
-- devuelve filas o es rechazada. Así se cumple RNF01: un usuario sin sesión
-- no puede leer datos.
--
-- Cada política tiene:
--   for select / insert / update / delete / all → qué operación controla
--   using (...)      → qué filas EXISTENTES puede ver o tocar
--   with check (...) → cómo deben quedar las filas NUEVAS o modificadas
--
-- RESUMEN DE PERMISOS (coincide con src/sesion.py):
--   Tabla       | Administrador | Tesorero         | Lector
--   ------------|---------------|------------------|-----------------
--   socios      | lee y escribe | lee              | lee
--   medidores   | lee y escribe | lee              | lee
--   tarifas     | lee y escribe | lee              | lee
--   lecturas    | lee y registra| lee              | lee y registra
--   planillas   | lee, crea, cobra | lee y cobra   | lee y crea
--   perfiles    | ve y edita todos | ve el suyo    | ve el suyo
--
-- "drop policy if exists" antes de cada "create policy" permite ejecutar
-- este archivo varias veces sin error.
-- ============================================================

-- ------------------------------------------------------------
-- Función auxiliar: devuelve el rol del usuario conectado.
-- security definer evita que las políticas de perfiles se llamen en bucle.
-- ------------------------------------------------------------
-- auth.uid() = identificador del usuario que inició sesión.
-- Si el usuario no tiene perfil o está desactivado (activo = false),
-- la función devuelve NULL, y "rol_actual() is not null" falla en todas
-- las políticas: un usuario desactivado no ve nada.
-- "stable" le indica a PostgreSQL que el resultado no cambia dentro de la
-- misma consulta, así la puede calcular una sola vez (más rápido).
create or replace function public.rol_actual()
returns text
language sql
stable
security definer
set search_path = public
as $$
    select rol from public.perfiles
    where id = auth.uid() and activo
$$;

-- ------------------------------------------------------------
-- Activar RLS en todas las tablas
-- ------------------------------------------------------------
-- Desde aquí, sin una política que lo permita, nadie puede leer ni escribir.
alter table public.perfiles  enable row level security;
alter table public.socios    enable row level security;
alter table public.medidores enable row level security;
alter table public.tarifas   enable row level security;
alter table public.lecturas  enable row level security;
alter table public.planillas enable row level security;

-- ------------------------------------------------------------
-- PERFILES: cada uno ve su perfil; el administrador ve y edita todos
-- ------------------------------------------------------------
drop policy if exists perfiles_leer on public.perfiles;
create policy perfiles_leer on public.perfiles
    for select to authenticated
    -- Ve su propia fila (para saber su rol al iniciar sesión) o, si es
    -- administrador, las de todos.
    using (id = auth.uid() or public.rol_actual() = 'administrador');

drop policy if exists perfiles_editar on public.perfiles;
create policy perfiles_editar on public.perfiles
    for update to authenticated
    -- Solo el administrador cambia roles o desactiva usuarios.
    using (public.rol_actual() = 'administrador')
    with check (public.rol_actual() = 'administrador');

-- ------------------------------------------------------------
-- SOCIOS y MEDIDORES: todos los roles leen; solo el administrador escribe
-- ------------------------------------------------------------
drop policy if exists socios_leer on public.socios;
create policy socios_leer on public.socios
    for select to authenticated
    -- Cualquier usuario activo (los tres roles) puede consultar socios.
    using (public.rol_actual() is not null);

drop policy if exists socios_escribir on public.socios;
create policy socios_escribir on public.socios
    for all to authenticated          -- "all" = insertar, modificar y borrar
    using (public.rol_actual() = 'administrador')
    with check (public.rol_actual() = 'administrador');

drop policy if exists medidores_leer on public.medidores;
create policy medidores_leer on public.medidores
    for select to authenticated
    using (public.rol_actual() is not null);

drop policy if exists medidores_escribir on public.medidores;
create policy medidores_escribir on public.medidores
    for all to authenticated
    using (public.rol_actual() = 'administrador')
    with check (public.rol_actual() = 'administrador');

-- ------------------------------------------------------------
-- TARIFAS: todos leen; solo el administrador crea o activa tarifas
-- ------------------------------------------------------------
drop policy if exists tarifas_leer on public.tarifas;
create policy tarifas_leer on public.tarifas
    for select to authenticated
    -- El lector necesita leer la tarifa activa para calcular la planilla.
    using (public.rol_actual() is not null);

drop policy if exists tarifas_escribir on public.tarifas;
create policy tarifas_escribir on public.tarifas
    for all to authenticated
    using (public.rol_actual() = 'administrador')
    with check (public.rol_actual() = 'administrador');

-- ------------------------------------------------------------
-- LECTURAS: todos leen; el lector y el administrador registran
-- ------------------------------------------------------------
drop policy if exists lecturas_leer on public.lecturas;
create policy lecturas_leer on public.lecturas
    for select to authenticated
    using (public.rol_actual() is not null);

drop policy if exists lecturas_insertar on public.lecturas;
create policy lecturas_insertar on public.lecturas
    for insert to authenticated
    with check (
        public.rol_actual() in ('lector', 'administrador')
        -- Nadie puede registrar una lectura a nombre de otro usuario.
        and registrado_por = auth.uid()
    );

drop policy if exists lecturas_borrar on public.lecturas;
create policy lecturas_borrar on public.lecturas
    for delete to authenticated
    -- El administrador puede borrar cualquier lectura; el lector solo las
    -- suyas. La aplicación lo usa para deshacer una lectura si su planilla
    -- no se pudo crear (ver src/lecturas/servicio_lecturas.py).
    using (public.rol_actual() = 'administrador'
           or (public.rol_actual() = 'lector' and registrado_por = auth.uid()));

-- ------------------------------------------------------------
-- PLANILLAS: todos leen; se crean junto con la lectura;
-- el tesorero y el administrador registran el pago
-- ------------------------------------------------------------
drop policy if exists planillas_leer on public.planillas;
create policy planillas_leer on public.planillas
    for select to authenticated
    using (public.rol_actual() is not null);

drop policy if exists planillas_insertar on public.planillas;
create policy planillas_insertar on public.planillas
    for insert to authenticated
    -- Quien registra la lectura crea su planilla, y siempre nace "Pendiente":
    -- nadie puede crear una planilla ya pagada.
    with check (public.rol_actual() in ('lector', 'administrador')
                and estado = 'Pendiente');

drop policy if exists planillas_pagar on public.planillas;
create policy planillas_pagar on public.planillas
    for update to authenticated
    using (public.rol_actual() in ('tesorero', 'administrador')
           and estado = 'Pendiente')            -- HU06: una planilla pagada no se cobra otra vez
    -- Después del cambio debe quedar "Pagado" y a nombre de quien cobró:
    -- así queda la constancia de qué usuario recibió el dinero.
    with check (public.rol_actual() in ('tesorero', 'administrador')
                and estado = 'Pagado'
                and cobrado_por = auth.uid());
