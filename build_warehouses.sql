\encoding UTF8
-- Builds the three warehouse variants from the cleaned source schema `pos`.
-- Run from the kit folder after load_postgres.sql:   psql -d <database> -f build_warehouses.sql
\set ON_ERROR_STOP on
\set load_dts '2025-01-02 02:00:00'
\i schemas/_staging.sql
DROP SCHEMA IF EXISTS star CASCADE;       CREATE SCHEMA star;
DROP SCHEMA IF EXISTS snowflake CASCADE;  CREATE SCHEMA snowflake;
DROP SCHEMA IF EXISTS datavault CASCADE;  CREATE SCHEMA datavault;
SET search_path TO star;       \i schemas/star_ddl.sql
                               \i schemas/star_load.sql
SET search_path TO snowflake;  \i schemas/snowflake_ddl.sql
                               \i schemas/snowflake_load.sql
SET search_path TO datavault;  \i schemas/datavault_ddl.sql
                               \i schemas/datavault_load.sql
ANALYZE;
