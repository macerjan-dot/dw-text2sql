-- Optional: a role that can read only the three warehouse variants.
-- Run once as the database owner:   psql -d worldcist -f reader_role.sql
-- Then set WORLDCIST_READER_ROLE=worldcist_reader in postavke.ps1 / postavke.sh.
-- Every gold and generated query then runs as this role and cannot see the pos or stg schemas.
\set ON_ERROR_STOP on
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'worldcist_reader') THEN
    CREATE ROLE worldcist_reader NOLOGIN;
  END IF;
END $$;
REVOKE ALL ON SCHEMA pos, stg FROM worldcist_reader;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA star, snowflake, datavault TO worldcist_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA star, snowflake, datavault TO worldcist_reader;
DO $$ BEGIN EXECUTE format('GRANT worldcist_reader TO %I', current_user); END $$;
SELECT 'worldcist_reader ready' AS status;
