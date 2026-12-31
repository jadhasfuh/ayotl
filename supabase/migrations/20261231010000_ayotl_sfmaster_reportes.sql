-- Reportes de preguntas de SF Master (Adrián, 30-dic-2026: «opciones para reportar la pregunta por parte
-- de los usuarios para tener feedback»). La app no tiene cuentas ni servidor propio: quien reporta manda
-- aquí el id de la pregunta, el motivo que eligió y, si quiere, un comentario. No se guarda la IP ni nada
-- que diga quién fue. Lo recibe src/app/api/sfmaster/reporte/route.ts.
--
-- Para leerlos:
--   select pregunta, motivo, count(*), max(creado) from ayotl.sfmaster_reportes
--    where not atendido group by 1, 2 order by 3 desc;
--   select creado, pregunta, motivo, idioma, comentario from ayotl.sfmaster_reportes
--    where not atendido and comentario is not null order by creado desc limit 50;

create table if not exists ayotl.sfmaster_reportes (
  id                bigint generated always as identity primary key,
  creado            timestamptz not null default now(),
  pregunta          text not null check (pregunta ~ '^[a-z]{3}-[a-z]{3}-[0-9]{4}$'),
  motivo            text not null check (motivo in ('respuesta', 'confusa', 'desactualizada', 'redaccion', 'traduccion', 'otro')),
  comentario        text check (comentario is null or length(comentario) between 1 and 500),
  version_app       text not null check (length(version_app) between 1 and 20),
  version_contenido text not null check (length(version_contenido) between 1 and 20),
  idioma            text not null check (idioma ~ '^[a-z]{2}$'),
  plataforma        text not null check (plataforma in ('android', 'ios', 'web')),
  pais              text not null check (pais ~ '^[A-Z0-9]{2}$'),
  atendido          boolean not null default false
);

create index if not exists sfmaster_reportes_pendientes on ayotl.sfmaster_reportes (pregunta) where not atendido;

-- Sólo el servidor: sin políticas para anon ni authenticated.
alter table ayotl.sfmaster_reportes enable row level security;
grant all on ayotl.sfmaster_reportes to service_role;
