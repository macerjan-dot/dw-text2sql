# Postavke za eksperiment (macOS / Linux).
# 1. Kopiraj ovu datoteku u postavke.sh i upiši svoje vrijednosti.
# 2. U svakom novom prozoru Terminala, u mapi paketa, pokreni:   source postavke.sh
# Datoteka postavke.sh sadrži lozinku i ključeve: ne šalji je nikome i ne stavljaj u repozitorij.

# Spajanje na PostgreSQL
export PGHOST=localhost
export PGPORT=5432
export PGUSER=postgres
export PGPASSWORD='UPISI_LOZINKU'
export PGDATABASE=worldcist

# API ključevi: upiši samo one koje koristiš, ostale ostavi zakomentirane
# export OPENROUTER_API_KEY='sk-or-...'
# export OPENAI_API_KEY='sk-...'
# export ANTHROPIC_API_KEY='sk-ant-...'
# export GEMINI_API_KEY='...'

# Neobavezno (vidi reader_role.sql): upiti se izvršavaju kao uloga koja čita samo tri sheme
# export WORLDCIST_READER_ROLE=worldcist_reader
