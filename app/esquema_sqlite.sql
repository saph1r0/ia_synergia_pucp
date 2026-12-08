-- Nina Willay · esquema inicial (mismo modelo para SQLite local y Supabase/Postgres).
-- Estados separados (acceptance E9, E10): borrador → aprobado_simulado. Ningún estado afirma envío real.

create table if not exists avisos (
    id            integer primary key autoincrement,      -- uuid en Supabase
    creado_utc    text not null,                           -- ISO 8601, UTC
    fecha_lima    text not null,                           -- YYYY-MM-DD del aviso
    distritos     text not null,                           -- JSON: lista de distritos piloto con señal
    texto         text not null,
    estado        text not null check (estado in ('aprobado_simulado')),
    canal         text not null default 'simulado',        -- no hay envío real en esta versión
    fuente_aviso  text not null,                           -- archivo de app/salidas que lo respalda
    canales       text not null default '[]',              -- JSON: canales elegidos al firmar (8-dic)
    sms           text,                                    -- texto corto del SMS (8-dic)
    perifoneo     text                                     -- guion de perifoneo, si se eligió (8-dic)
);
-- Una base creada antes del 8-dic no tiene las tres últimas columnas: app/almacen.py las agrega al abrirla.

create table if not exists cache_gfs (
    id            integer primary key autoincrement,
    descargado_utc text not null,
    inicio_utc    text not null,
    fin_utc       text not null,
    fuente        text not null
);
