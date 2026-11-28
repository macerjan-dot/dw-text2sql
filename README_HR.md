# Eksperiment: shema skladišta podataka i točnost LLM text-to-SQL

Paket sadrži sve što treba za eksperiment iz rada: podatke, tri varijante skladišta (zvjezdasta i pahuljasta shema te Data Vault 2.0), 60 pitanja s referentnim upitima i skripte koje pokreću modele i računaju rezultate.

**Detaljne upute korak po korak su u `UPUTE.html` (otvori u pregledniku) i `UPUTE.md` (isti sadržaj).** Ovdje je samo kratki pregled.

## Sadržaj

| Datoteka | Čemu služi |
|---|---|
| `UPUTE.html`, `UPUTE.md` | Detaljne upute: instalacija, modeli i ključevi, troškovi, pokretanje, kodiranje pogrešaka, česti problemi |
| `postavke_primjer.ps1`, `postavke_primjer.sh` | Predložak za spajanje na bazu i API ključeve (Windows / macOS i Linux) |
| `data/`, `load_postgres.sql` | Očišćeni i anonimizirani podaci, učitavaju se u shemu `pos` (opis u `DATA_README.md`) |
| `schemas/`, `build_warehouses.sql` | DDL i punjenje triju varijanti; grade sheme `star`, `snowflake` i `datavault` |
| `questions.py` | 60 pitanja (Q01–Q20 jednostavna, Q21–Q40 srednja, Q41–Q60 teška) i referentni upit za svaku varijantu |
| `validate_gold.py` | Provjerava da sve tri varijante za svako pitanje daju isti rezultat i zapisuje `questions.json` |
| `run_experiment.py` | Šalje pitanja modelu, izvršava generirani SQL i boduje ga |
| `analyze.py` | Generira tablice za rad (`results_tables.md`) i datoteku za ručno kodiranje pogrešaka (`errors_for_coding.csv`) |
| `make_figures.py`, `figures/` | Slika 1: PNG za cijelu sliku te PNG i SVG za svaki panel |
| `check_setup.py` | Provjera baze, paketa, pitanja i ključeva prije pokretanja modela (bez API poziva) |
| `models.example.json`, `run_all.py` | Popis modela i pokretanje svih modela jednom naredbom, s istim postavkama |
| `stats.py` | Intervali pouzdanosti, McNemar po modelu, GEE regresija; Tablice 3–6 u obliku za rad (`paper_tables.md`) |
| `agreement.py` | Cohenov kappa ako pogreške kodiraju dvije osobe |
| `check_anonymity.py` | Provjera paketa i PDF-a rada prije slanja recenzentima |
| `reader_role.sql` | Neobavezna uloga koja smije čitati samo tri sheme |
| `tests/` | Testovi bodovanja i statistike |

## Što treba

- Python 3.10 ili noviji: `pip install -r requirements.txt`
- PostgreSQL (testirano na 16.15)
- API ključ za modele koje testiraš. Skripta radi s bilo kojim OpenAI-kompatibilnim sučeljem.

## Koraci

Sve naredbe pokreći iz ove mape. Postavke baze čitaju se iz standardnih varijabli `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` i `PGPASSWORD`.

1. Napravi bazu i učitaj podatke:
   ```
   createdb -E UTF8 -T template0 worldcist
   psql -d worldcist -f load_postgres.sql
   psql -d worldcist -f build_warehouses.sql
   ```
2. Provjeri referentne upite (ispis mora završiti s `ALL CONSISTENT`) i postavke:
   ```
   python validate_gold.py
   python check_setup.py
   ```
3. Probni prolaz bez API-ja. Sve mora biti `correct`, a nakon toga obriši probnu datoteku:
   ```
   python run_experiment.py --model test --mock gold --reps 1
   rm results/test.jsonl
   ```
4. Probni prolaz s pravim modelom (3 pitanja × 3 sheme = 9 poziva), pa pravi prolaz za svaki model (60 pitanja × 3 sheme × 3 ponavljanja = 540 poziva po modelu). Obje naredbe moraju imati iste ostale postavke:
   ```
   python run_experiment.py --model <naziv modela> --questions Q01,Q25,Q50 --reps 1
   python run_experiment.py --model <naziv modela>
   ```
   - API ključ je u varijabli okoline (vidi `postavke_primjer.*`); zadano se čita `OPENAI_API_KEY`.
   - Za drugog pružatelja dodaj `--base-url <adresa sučelja>` i `--api-key-env <ime varijable s ključem>`.
   - Za lokalni model bez ključa koristi `--api-key-env NONE`.
   - Za novije Claude modele dodaj `--temperature none`. Ako model ne prima `temperature` ili traži `max_completion_tokens`, skripta to i sama ispravi.
   - Ograničenja broja poziva i pogreške poslužitelja skripta sama ponavlja; nakon 5 neuspjelih poziva zaredom stane.
   - Ako se izvođenje prekine, ista naredba nastavlja tamo gdje je stalo.
5. Izračunaj rezultate:
   ```
   python analyze.py
   python stats.py
   ```
   U `results_tables.md` su tablice za rad i tablica *Run details* (nazivi modela, postavke, datumi, tokeni).
6. U `errors_for_coding.csv` u zadnji stupac upiši kategoriju pogreške za svaki neuspjeli pokušaj (Tablica 6, RQ3).

## Napomene

- U radu navedi točan naziv i verziju svakog modela te datum pokretanja. Naziv koji je vratio pružatelj zapisuje se u polje `model_reported` u `results/<model>.jsonl`.
- Ključ anonimizacije nije dio paketa i ne smije se dodavati, ni ovdje ni u javni repozitorij.
- Ako mijenjaš pitanja ili sheme, ponovno pokreni `validate_gold.py` prije eksperimenta.

## Rezultati pokretanja od 27. 11. 2026. i skripte za analizu

- `results/`, `logs/`: sirovi izlazi 3.780 pokretanja; `results_tables.md`, `results_stats.md`, `paper_tables.md`.
- `precode_errors.py` daje PRIJEDLOG kategorija pogrešaka u `errors_precoded.csv` (stupac `rule` kaže zašto). Dvije nove podvrste kategorije misc: `zero_fill` (dodane prazne grupe s nulom) i `returns_excluded` (izostavljeni povrati kod "prodano"). Pregledaj i ispravi stupac s kategorijom, pa ponovno pokreni `python stats.py --coded errors_precoded.csv`.
- `verify_alt.py` provjerava povrate izvršavanjem, `verify_paper_numbers.py` ponovno računa brojke iz rada.
- `inspect_q.py Q04 datavault` pokazuje pitanje, točan upit i najčešće pogrešne upite.
