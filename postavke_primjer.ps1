# Postavke za eksperiment (Windows PowerShell).
# 1. Kopiraj ovu datoteku u postavke.ps1 i upiši svoje vrijednosti.
# 2. U svakom novom prozoru PowerShella, u mapi paketa, pokreni:   . .\postavke.ps1
# Datoteka postavke.ps1 sadrži lozinku i ključeve: ne šalji je nikome i ne stavljaj u repozitorij.

# Spajanje na PostgreSQL
$env:PGHOST     = "localhost"
$env:PGPORT     = "5432"
$env:PGUSER     = "postgres"
$env:PGPASSWORD = "UPISI_LOZINKU"
$env:PGDATABASE = "worldcist"

# Ako psql nije prepoznat, otkomentiraj i prilagodi verziju:
# $env:Path += ";C:\Program Files\PostgreSQL\16\bin"

# API ključevi: upiši samo one koje koristiš, ostale ostavi zakomentirane
# $env:OPENROUTER_API_KEY = "sk-or-..."
# $env:OPENAI_API_KEY     = "sk-..."
# $env:ANTHROPIC_API_KEY  = "sk-ant-..."
# $env:GEMINI_API_KEY     = "..."

# Neobavezno (vidi reader_role.sql): upiti se izvrsavaju kao uloga koja cita samo tri sheme
# $env:WORLDCIST_READER_ROLE = "worldcist_reader"
