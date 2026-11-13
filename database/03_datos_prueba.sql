-- ============================================================
-- 📁 RUTA : database/03_datos_prueba.sql
-- 📌 ARCHIVO: 03_datos_prueba.sql
-- 📝 RESUMEN: Carga datos de prueba: una tarifa activa, socios con
--             cédulas válidas y sus medidores. También muestra cómo
--             asignar el rol a cada usuario creado en Supabase Auth.
-- DÓNDE SE EJECUTA: Supabase → SQL Editor → New query → pegar → Run.
-- ORDEN: ejecutar DESPUÉS de 02_politicas_rls.sql
-- 👥 AUTORES : Equipo MingaAgua — UEES, Ingeniería de Software II (2026)
--             Alvear Mora, Odeth Anai
--             Bejar Martillo, Daniel Fabricio
--             Quichimbo Collaguazo, Pablo Gonzalo (Scrum Master)
--             Quimi Cobos, Andrés Alberto
--             Zambrano Salazar, Lirys Nayely
-- ============================================================
--
-- PARA QUÉ SIRVE: tener datos con los que probar y demostrar la aplicación
-- en la exposición sin tener que escribirlos a mano.
-- Todos los insert están escritos para poder ejecutar el archivo varias
-- veces sin duplicar nada ("where not exists" y "on conflict do nothing").
-- Las cédulas son FICTICIAS, pero cumplen el dígito verificador para que
-- la validación de la aplicación las acepte.
-- ============================================================

-- ------------------------------------------------------------
-- 1. Tarifa de prueba: 3.00 USD con 10 m³ incluidos y 0.25 USD por m³ extra
-- ------------------------------------------------------------
-- Es la misma tarifa del ejemplo del Documento Visión.
-- Solo se inserta si todavía no hay ninguna tarifa activa.
insert into public.tarifas (valor_base, m3_incluidos, valor_m3_adicional, vigente_desde, activa)
select 3.00, 10, 0.25, current_date, true
where not exists (select 1 from public.tarifas where activa);

-- ------------------------------------------------------------
-- 2. Socios de prueba (cédulas ficticias con dígito verificador válido)
-- ------------------------------------------------------------
-- Si una cédula ya existe, "on conflict (cedula) do nothing" la salta.
insert into public.socios (cedula, nombres, apellidos, telefono, sector) values
    ('1710034065', 'María José',   'Guamán Pilco',     '0991234567', 'Barrio Central'),
    ('0926687856', 'Luis Alberto', 'Mendoza Vera',     '0987654321', 'La Loma'),
    ('1104680135', 'Rosa Elena',   'Chalán Quizhpe',   '0998877665', 'San José'),
    ('1301234561', 'Carlos Iván',  'Zambrano Cedeño',  '0981122334', 'Barrio Central')
on conflict (cedula) do nothing;

-- ------------------------------------------------------------
-- 3. Un medidor para cada socio de prueba
-- ------------------------------------------------------------
-- Se arma una pequeña tabla temporal (cédula, número de medidor) con
-- "values" y se une (join) con socios para obtener el id de cada socio.
insert into public.medidores (socio_id, numero, fecha_instalacion)
select s.id, m.numero, current_date
from (values
    ('1710034065', 'MED-0001'),
    ('0926687856', 'MED-0002'),
    ('1104680135', 'MED-0003'),
    ('1301234561', 'MED-0004')
) as m(cedula, numero)
join public.socios s on s.cedula = m.cedula
on conflict (numero) do nothing;

-- ------------------------------------------------------------
-- 4. ROLES DE LOS USUARIOS
-- Primero crea cada usuario en Supabase → Authentication → Users →
-- Add user (correo y contraseña). El perfil se crea solo con rol 'lector'.
-- Luego cambia el correo de abajo y ejecuta la línea que corresponda.
-- ------------------------------------------------------------
-- Están comentadas (con --) porque cada equipo usa sus propios correos.
-- Para usarlas: quite los "--" del inicio, cambie el correo y ejecute.
-- update public.perfiles set rol = 'administrador', nombres = 'Administrador de prueba'
-- where id = (select id from auth.users where email = 'admin@correo.com');

-- update public.perfiles set rol = 'tesorero', nombres = 'Tesorero de prueba'
-- where id = (select id from auth.users where email = 'tesorero@correo.com');

-- update public.perfiles set rol = 'lector', nombres = 'Lector de prueba'
-- where id = (select id from auth.users where email = 'lector@correo.com');

-- ------------------------------------------------------------
-- Verificación (ejecutar al final): cuántos registros hay en cada tabla
-- ------------------------------------------------------------
-- Resultado esperado tras la primera ejecución: socios 4, medidores 4,
-- tarifas 1, lecturas 0, planillas 0 y un perfil por cada usuario creado.
select 'perfiles' as tabla, count(*) from public.perfiles
union all select 'socios', count(*) from public.socios
union all select 'medidores', count(*) from public.medidores
union all select 'tarifas', count(*) from public.tarifas
union all select 'lecturas', count(*) from public.lecturas
union all select 'planillas', count(*) from public.planillas;
