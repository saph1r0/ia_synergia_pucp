-- Nina Willay · esquema inicial en Supabase (Postgres).
-- Avisos aprobados por un operador de la municipalidad. Estado fijo: aprobado_simulado (no se envía nada).
create table if not exists public.avisos (
  id bigint generated always as identity primary key,
  creado_utc timestamptz not null default now(),
  fecha_lima date not null,
  distritos jsonb not null,
  texto text not null check (char_length(texto) between 10 and 600),
  estado text not null default 'aprobado_simulado' check (estado = 'aprobado_simulado'),
  canal text not null default 'simulado' check (canal = 'simulado'),
  fuente_aviso text,
  operador uuid references auth.users(id)
);

create table if not exists public.cache_gfs (
  clave text primary key,
  obtenido_utc timestamptz not null default now(),
  datos jsonb not null
);

-- Sin acceso anónimo: solo operadores autenticados (y el servidor con la clave de servicio).
alter table public.avisos enable row level security;
alter table public.cache_gfs enable row level security;

create policy avisos_operador_lee on public.avisos for select to authenticated using (true);
create policy avisos_operador_crea on public.avisos for insert to authenticated
  with check (operador = auth.uid());
create policy cache_sin_acceso on public.cache_gfs for all to authenticated using (false) with check (false);
