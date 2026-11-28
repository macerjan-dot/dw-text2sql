# Upute za pokretanje eksperimenta

Ovo su upute korak po korak za eksperiment iz rada za WorldCIST'27. Na kraju dobiješ tablice s rezultatima za poglavlje 4 i datoteku za kodiranje pogrešaka (RQ3).

**Rokovi.** Rad se predaje do **6. 12. 2026.** Eksperiment bi trebao biti gotov do otprilike 30. 11., da ostane vremena za kodiranje pogrešaka i pisanje rezultata.

**Gdje se što radi.** Sve se pokreće iz mape `worldcist_eksperiment` (u njoj je ova datoteka). Naredbe za Windows pišu se u PowerShell, a za macOS i Linux u Terminal. Kad se naredbe razlikuju, navedene su obje.


## Pregled koraka

| Korak | Što radiš | Koliko traje |
|---|---|---|
| 1 | Instaliraš Python i PostgreSQL (ako ih nemaš) | 15 min |
| 2 | Instaliraš Python pakete i postaviš spajanje na bazu | 5 min |
| 3 | Napraviš bazu, učitaš podatke i izgradiš tri sheme | 2 min |
| 4 | Provjeriš referentne upite i napraviš probni prolaz bez modela | 2 min |
| 5 | Odabereš modele, otvoriš račun, uzmeš API ključ i uplatiš kredit | 20–30 min |
| 6 | Probni prolaz s pravim modelom (9 poziva) | 5 min po modelu |
| 7 | Puni prolaz (540 poziva po modelu) | otprilike 30 min do 3 h po modelu |
| 8 | Izračunaš rezultate | 1 min |
| 9 | Kodiraš pogreške | ovisi o broju pogrešaka |
| 10 | Pošalješ mi rezultate | — |

Trajanje 7. koraka je gruba procjena. Najviše ovisi o tome koliko model razmišlja prije odgovora.


## 1. Python i PostgreSQL

### Python (3.10 ili noviji)

Provjeri imaš li ga:

```
python --version        # Windows
python3 --version       # macOS / Linux
```

Ako ga nemaš:

- **Windows**: instalacija s [python.org/downloads](https://www.python.org/downloads/). Na prvom ekranu instalacije označi **"Add python.exe to PATH"**.
- **macOS**: `brew install python` ili instalacija s python.org.
- **Linux**: `sudo apt install python3 python3-pip python3-venv`.

U ostatku uputa piše `python`. Na macOS-u i Linuxu umjesto toga piši `python3`.

### PostgreSQL (16 ili noviji)

Skripte su testirane na PostgreSQL-u 16.15. Ako već imaš PostgreSQL 16 ili 17, ništa ne instaliraš.

Provjeri jesu li `psql` i `createdb` dostupni iz naredbenog retka:

```
psql --version
```

Na **Windowsu** se uz EDB instalaciju često dogodi da `psql` nije prepoznat. Mapa `bin` tada nije u PATH-u. Za trenutni prozor PowerShella to riješiš ovako (verziju u putanji prilagodi svojoj):

```
$env:Path += ";C:\Program Files\PostgreSQL\16\bin"
```


## 2. Paketi i spajanje na bazu

Otvori naredbeni redak u mapi `worldcist_eksperiment`:

- **Windows**: u File Exploreru otvori mapu, desni klik na prazno mjesto → **Otvori u terminalu** (ili Shift + desni klik → "Open PowerShell window here").
- **macOS / Linux**: `cd` do mape.

### Python paketi

```
python -m pip install -r requirements.txt
```

Instaliraju se `psycopg2-binary` (spajanje na PostgreSQL), `openai` (klijent kojim se zovu svi modeli, ne samo OpenAI-jevi) i `pillow` (samo za crtanje slike, ne treba za eksperiment).

### Spajanje na bazu

Skripte čitaju standardne PostgreSQL varijable okoline. Najlakše je napraviti datoteku s postavkama.

**Windows.** Kopiraj `postavke_primjer.ps1` u `postavke.ps1`, otvori je u Notepadu, upiši lozinku (i kasnije ključeve) i spremi. U svakom novom prozoru PowerShella učitaš je ovako:

```
. .\postavke.ps1
```

Ako PowerShell javi da je pokretanje skripti onemogućeno, jednom pokreni `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. Druga mogućnost je da retke iz datoteke kopiraš i zalijepiš u prozor.

**macOS / Linux.** Kopiraj `postavke_primjer.sh` u `postavke.sh`, upiši vrijednosti i u svakom novom prozoru pokreni:

```
source postavke.sh
```

Postavke vrijede samo u prozoru u kojem si ih učitala. Ako otvoriš novi prozor, učitaj ih ponovno.

`postavke.ps1` i `postavke.sh` sadrže lozinku i API ključeve. Nemoj ih nikome slati, stavljati u repozitorij ni prilagati radu.


## 3. Baza, podaci i tri sheme

```
createdb -E UTF8 -T template0 worldcist
psql -d worldcist -f load_postgres.sql
psql -d worldcist -f build_warehouses.sql
```

Nakon `load_postgres.sql` mora se ispisati ovo:

| tablica | count |
|---|---:|
| store | 2 |
| cashier | 4 |
| supplier | 52 |
| product | 3844 |
| receipt | 9250 |
| receipt_line | 24575 |

`build_warehouses.sql` ispisuje samo nekoliko `NOTICE` poruka i ne smije ispisati nijedan `ERROR`. Gradi sheme `star`, `snowflake` i `datavault` (te pomoćnu shemu `stg`).

Ako baza `worldcist` već postoji iz nekog ranijeg pokušaja, obriši je s `dropdb worldcist` i kreni ispočetka. Skripte uvijek pokreći iz mape paketa, jer `load_postgres.sql` traži podatke u podmapi `data`.


## 4. Provjera i probni prolaz bez modela

### Provjera referentnih upita

```
python validate_gold.py
```

Ispisuje 60 redaka (`Q01 simple ok …` do `Q60 hard ok …`), zatim prosječan broj spajanja po razini. Zadnji redak mora biti:

```
questions.json written; ALL CONSISTENT
```

Ova skripta napravi i `questions.json` koji trebaju ostale skripte. Ako zadnji redak nije `ALL CONSISTENT`, stani i pošalji mi cijeli ispis.

### Probni prolaz bez API-ja

Ovaj prolaz ne zove nijedan model. Umjesto modela vraća referentne upite, pa provjerava cijeli lanac od baze do bodovanja:

```
python run_experiment.py --model test --mock gold --reps 1
```

Svih 180 redaka mora završiti s `correct`, a zadnji redak je `results/test.jsonl: 180 runs saved.` (na Windowsu `results\test.jsonl`). Nakon toga obriši probnu datoteku, da ne uđe u rezultate:

```
Remove-Item results\test.jsonl      # Windows
rm results/test.jsonl               # macOS / Linux
```

### Provjera postavki (nova skripta)

```
python check_setup.py
```

Provjeri Python i pakete, spajanje na bazu, verziju PostgreSQL-a (tu verziju upisujemo u 3.5), broj redaka u sve tri sheme, `questions.json`, i ako postoji `models.json`, jesu li postavljeni ključevi. Ne zove nijedan model. Zadnji redak mora biti `All checks passed.`

Ako želiš, pokreni i testove bodovanja (ne trebaju bazu ni ključ): `python -m pytest tests` ili `python tests/test_core.py`.

### Neobavezno: uloga koja smije čitati samo tri sheme

```
psql -d worldcist -f reader_role.sql
```

Zatim u `postavke.ps1` / `postavke.sh` otkomentiraj redak s `WORLDCIST_READER_ROLE`. Svi upiti (referentni i generirani) tada se izvršavaju kao uloga koja vidi samo sheme `star`, `snowflake` i `datavault`, a ne izvorne podatke (`pos`) ni staging (`stg`). To je dodatna zaštita valjanosti; ako je koristiš, napiši mi pa to dodam u 3.5.


## 5. Modeli, API ključevi i kredit

### Koje modele odabrati

Za rad trebaju barem tri modela, a bolje četiri:

- dva ili tri komercijalna modela različitih pružatelja,
- barem jedan model s otvorenim težinama (open-weight).

Prijedlog: jedan OpenAI-jev, jedan Anthropicov i jedan Googleov model te jedan otvoreni model. Svi trebaju biti noviji modeli srednje ili vrhunske klase, jer recenzenti očekuju aktualne modele.

Nazivi modela ispod vrijede na dan 21. 11. 2026. Prije pokretanja provjeri ih na stranici pružatelja, jer se mijenjaju.

**OpenAI**

- `--model gpt-6.2-sol` (ili jači `gpt-6.2-astra`)
- `--base-url` se ne navodi, ključ je u `OPENAI_API_KEY` (to je zadano, pa ni `--api-key-env` ne treba)
- Modeli razmišljaju prije odgovora. [Popis modela](https://developers.openai.com/api/docs/models)

**Anthropic**

- `--model claude-sonnet-5-5` (ili jači `claude-opus-5-5`)
- `--base-url https://api.anthropic.com/v1/ --api-key-env ANTHROPIC_API_KEY`
- Dodaj `--temperature none`, jer noviji Claude modeli ne primaju temperaturu ispod 1. Skripta bi se i sama prilagodila, ali tako nema suvišnih odbijenih poziva. [Dokumentacija](https://platform.claude.com/docs/en/api/openai-sdk)

**Google**

- `--model` npr. `gemini-3.8-flash`; točan naziv uzmi u Google AI Studiju
- `--base-url https://generativelanguage.googleapis.com/v1beta/openai/ --api-key-env GEMINI_API_KEY`
- Ključ se uzima u Google AI Studiju. Modeli Gemini 3 uvijek razmišljaju. [Dokumentacija](https://ai.google.dev/gemini-api/docs/openai)

**Otvoreni model preko OpenRoutera**

- `--model` npr. `deepseek/deepseek-v4-flash` ili `z-ai/glm-5.2`; točan naziv kopiraj s [openrouter.ai/models](https://openrouter.ai/models)
- `--base-url https://openrouter.ai/api/v1 --api-key-env OPENROUTER_API_KEY`
- Primjeri su s [OpenRouterovog popisa važnih otvorenih modela](https://openrouter.ai/blog/insights/the-open-weight-models-that-matter-june-2026/) iz lipnja 2026.

**Najjednostavnije: sve preko OpenRoutera.** Kod [OpenRoutera](https://openrouter.ai/docs/quickstart) jedan ključ i jedan kredit pokrivaju i OpenAI-jeve, Anthropicove i Googleove modele i otvorene modele. Tada za svaki model koristiš `--base-url https://openrouter.ai/api/v1 --api-key-env OPENROUTER_API_KEY`, a samo mijenjaš `--model` (npr. `openai/…`, `anthropic/…`, `google/…`, točne nazive kopiraš s openrouter.ai/models). U radu tada napišeš da su modeli pozvani preko OpenRoutera.

**Lokalni model (Ollama).** Moguće je, ali samo uz jaku grafičku karticu, pa preporučujem OpenRouter. Ako ipak koristiš Ollamu: `--base-url http://localhost:11434/v1/ --api-key-env NONE`. Ollama uz manje od 24 GB grafičke memorije koristi kontekst od samo 4.000 tokena. Upit sa shemom Data Vaulta ima oko 2.500 tokena, pa s odgovorom i razmišljanjem lako prijeđe tu granicu, a Ollama tada bez upozorenja odreže početak upita. Zato Ollamu pokreni s većim kontekstom, npr. `OLLAMA_CONTEXT_LENGTH=32000 ollama serve` ([dokumentacija](https://docs.ollama.com/context-length)).

### Ključ i kredit

Kod svakog pružatelja kojeg koristiš:

1. Napravi račun i u postavkama računa otvori dio s API ključevima (API keys).
2. Napravi novi ključ i odmah ga upiši u `postavke.ps1` ili `postavke.sh`. Ključ se često prikaže samo jednom.
3. U dijelu za plaćanje (Billing ili Credits) uplati kredit. Pretplata na chat (npr. ChatGPT Plus ili Claude Pro) ne vrijedi za API.

### Koliko će koštati

Po modelu ide otprilike **0,8 milijuna ulaznih tokena**. Najveći dio su sheme koje se šalju uz svako pitanje. Izlaznih tokena ima malo ako model ne razmišlja, a kod modela koji razmišljaju može ih biti i nekoliko puta više od ulaznih.

Trošak dobiješ formulom: ulaz (u milijunima tokena) × cijena ulaza + izlaz (u milijunima tokena) × cijena izlaza. Za primjer, OpenAI za `gpt-6.2-sol` navodi 2 $ za milijun ulaznih i 10 $ za milijun izlaznih tokena. Za taj model sam ulaz košta oko 1,6 $, a s razmišljanjem je ukupno otprilike 5–20 $. To je procjena. Precizniju brojku daje probni prolaz u 6. koraku:

> potrošeni tokeni u probnom prolazu (9 poziva) × 60 = potrošnja za cijeli model (540 poziva)

Tokene iz probnog prolaza vidiš u tablici *Run details* nakon `python analyze.py` (vidi 8. korak). Uplati malo više od izračuna. Ako kredit nestane usred prolaza, samo nadoplatiš i pokreneš istu naredbu.


## 6. Probni prolaz s pravim modelom

Prije punog prolaza pusti svaki model na tri pitanja (po jedno jednostavno, srednje i teško), na sve tri sheme, jednom. To je 9 poziva:

```
python run_experiment.py --model gpt-6.2-sol --questions Q01,Q25,Q50 --reps 1
```

Primjer za Claude izravno kod Anthropica:

```
python run_experiment.py --model claude-sonnet-5-5 --base-url https://api.anthropic.com/v1/ --api-key-env ANTHROPIC_API_KEY --temperature none --questions Q01,Q25,Q50 --reps 1
```

Primjer za otvoreni model preko OpenRoutera:

```
python run_experiment.py --model deepseek/deepseek-v4-flash --base-url https://openrouter.ai/api/v1 --api-key-env OPENROUTER_API_KEY --questions Q01,Q25,Q50 --reps 1
```

**Što je u redu.** Svaki od 9 redaka završi s `correct`, `wrong_result`, `exec_error`, `timeout` ili `no_sql`. To su pravi ishodi, i pogrešni odgovori su dio rezultata.

**Što nije u redu i što napraviti:**

- `api_error` u svakom retku: kriv naziv modela, ključ ili `--base-url`, ili nema kredita. Poruka u retku kaže što je problem. Nakon 5 neuspjelih poziva zaredom skripta sama stane.
- Gotovo sve je `no_sql`: otvori `results/<model>.jsonl` (u Notepadu ili VS Codeu) i pogledaj polja `error` i `finish_reason`. Ako je `finish_reason` jednak `"length"`, model je potrošio sve izlazne tokene na razmišljanje. Obriši datoteku i ponovi s `--max-tokens 32000`.
- Poruke `the model does not accept temperature…` ili `…max_completion_tokens…` nisu greška. Skripta se prilagodi modelu i zapiše što je stvarno poslano.

**Važno: iste postavke za sve pozive jednog modela.** Probni prolaz se računa u puni prolaz: tih 9 poziva se kasnije ne ponavlja. To je u redu samo ako u punom prolazu koristiš potpuno istu naredbu, bez `--questions` i s `--reps 3`. Ako mijenjaš bilo koju postavku (`--max-tokens`, `--temperature`, `--extra`), najprije obriši `results/<model>.jsonl`.


## 7. Puni prolaz

Za svaki model ista naredba kao u probnom prolazu, samo bez `--questions` i `--reps`. Zadano je 3 ponavljanja, pa je to 60 pitanja × 3 sheme × 3 ponavljanja = 540 poziva. Svaki model pokrećeš posebnom naredbom.

OpenAI:

```
python run_experiment.py --model gpt-6.2-sol
```

Claude izravno kod Anthropica:

```
python run_experiment.py --model claude-sonnet-5-5 --base-url https://api.anthropic.com/v1/ --api-key-env ANTHROPIC_API_KEY --temperature none
```

Otvoreni model preko OpenRoutera:

```
python run_experiment.py --model deepseek/deepseek-v4-flash --base-url https://openrouter.ai/api/v1 --api-key-env OPENROUTER_API_KEY
```

Na što paziti:

- Svaki model zapisuje svoju datoteku `results/<model>.jsonl`. Više modela možeš pustiti istovremeno, svaki u svojem prozoru (u svakom učitaj postavke).
- Prolaz možeš prekinuti s **Ctrl + C**. Ista naredba kasnije nastavlja tamo gdje je stala. Isto vrijedi ako se računalo ugasi ili izgubi internet.
- Isključi spavanje računala dok traje prolaz (Windows: Postavke → Sustav → Napajanje i baterija).
- Kad naiđe na ograničenje broja poziva (rate limit), skripta sama čeka i pokuša ponovno.
- Na kraju piše `results/<model>.jsonl: 540 runs saved.` Ako piše i `… calls failed at the API and were not saved`, pokreni istu naredbu još jednom, dok ne dobiješ 540.

**Svi modeli jednom naredbom (novo).** Kopiraj `models.example.json` u `models.json`, upiši točne nazive modela (i po potrebi `temperature`, `max_tokens`, `extra`) i pokreni:

```
python run_all.py --test      # probni prolaz, 9 poziva po modelu
python run_all.py             # puni prolaz, 540 poziva po modelu
python run_all.py --only anthropic   # samo jedan model iz popisa
```

`run_all.py` za svaki model pokreće `run_experiment.py` s istim postavkama u probnom i punom prolazu, pa ne možeš slučajno promijeniti neku postavku između njih. `python run_all.py --dry-run` samo ispiše naredbe. `models.json` ne stavljaj u repozitorij.

**Razmišljanje (reasoning).** Modele pokreni s njihovim zadanim postavkama razmišljanja. Ako baš želiš promijeniti razinu, skripta prima `--extra reasoning_effort=low` (ili `medium`, `high`). Tada to moraš navesti u radu i koristiti istu postavku za sve pozive tog modela.


## 8. Rezultati

```
python analyze.py
```

Napravi dvije datoteke:

- `results_tables.md`: sve tablice za poglavlje 4 (točnost po modelu i shemi, po razini, po broju spajanja, ishodi, McNemarov test, stabilnost ponavljanja, točnost po pitanju) te tablicu *Run details*. U toj tablici je naziv modela koji je vratio pružatelj, poslane postavke, datumi pokretanja i potrošeni tokeni. To ide u poglavlje 3.4.
- `errors_for_coding.csv`: svi neuspjeli pokušaji, za 9. korak.

**Kontrola.** U prvoj tablici stupac `n per variant` mora za svaki model biti **180** (60 pitanja × 3 ponavljanja). Ako je manje, neki pozivi nisu uspjeli. Pokreni ponovno naredbu iz 7. koraka za taj model pa opet `python analyze.py`.

**Dodatna statistika (novo).** Nakon `analyze.py` pokreni:

```
python stats.py
```

Napravi dvije datoteke:

- `results_stats.md`: točnost s 95 % intervalima pouzdanosti (bootstrap po pitanjima), McNemarov test za svaki model posebno i zajedno (b, c, točna p i usporedba s 0,05/3), logistička regresija GEE (shema i model kao prediktori, grupiranje po pitanju) koja ne pretpostavlja neovisnost modela na istom pitanju, točnost po modelu i razini, broj odgovora odrezanih ograničenjem izlaza i stabilnost ponavljanja. GEE treba `pandas` i `statsmodels` (`python -m pip install pandas statsmodels`); bez njih se samo taj dio preskoči.
- `paper_tables.md`: Tablice 3–6 točno u obliku iz rada.

Kad kodiraš pogreške, pokreni `python stats.py --coded errors_coded.csv` (ili `.xlsx`, uz `python -m pip install openpyxl`), pa Tablica 6 dobije i ručne kategorije. Skripta javi ako je neka kategorija krivo upisana.

`analyze.py` možeš pokrenuti kad god želiš, i dok neki modeli još nisu gotovi. Uvijek računa iz svega što je u mapi `results`.


## 9. Kodiranje pogrešaka (RQ3)

### Otvaranje datoteke

U Excelu nemoj otvarati `errors_for_coding.csv` dvoklikom, jer hrvatski Excel očekuje točku-zarez pa sve ode u jedan stupac. Umjesto toga:

Excel → **Podaci** → **Iz teksta/CSV-a** → odaberi datoteku → podrijetlo datoteke **65001: Unicode (UTF-8)**, graničnik **zarez** → **Učitaj**.

Može i u LibreOffice Calcu ili Google Sheetsu. Kodiranu datoteku možeš spremiti kao `.xlsx`, ja je mogu pročitati.

U svakom retku su model, shema, pitanje, ishod, poruka o pogrešci, tekst pitanja, upit koji je model napisao (`sql`) i referentni upit (`gold_sql`). U zadnji stupac, `error_category`, upisuješ jednu kategoriju.

### Kategorije

Kategorije su iz rada (prema Pourrezi i Rafieiju, uz dvije za skladišta). Ako ih promijeniš, javi mi, da uskladim tekst u 3.5.

| Upiši | Kada | Primjer |
|---|---|---|
| `schema_linking` | Kriva ili nepostojeća tablica ili stupac, kriva mjera ili kriva vrijednost u filtru | Zbraja `cost_amount` umjesto `sales_amount`; traži stupac `store` koji ne postoji; filtrira `'Store1'` umjesto `'Store 1'` |
| `join` | Nedostaje spajanje, kriv uvjet spajanja ili spajanje po krivom ključu | Spaja proizvode samo po šifri, a ista šifra postoji u obje trgovine; nedostaje uvjet spajanja pa nastane Kartezijev produkt |
| `group_by` | Krivo grupiranje | Grupira po nazivu blagajnika kad treba po trgovini i blagajniku; nedostaje stupac u GROUP BY |
| `nesting` | Pogreška u podupitu, CTE-u, prozorskoj funkciji ili skupovnoj operaciji | Rangira preko svih trgovina umjesto unutar svake trgovine; kriva usporedba s prosjekom u podupitu |
| `invalid_sql` | Upit se ne može izvršiti zbog samog SQL-a, a ne zbog sheme | Sintaksna greška; nepostojeća funkcija; nespojivi tipovi |
| `fan_out` | Dvostruko brojanje jer je spajanje na krivoj razini detalja (granulaciji) | Broji stavke računa umjesto računa; zbraja iznos nakon spajanja koje umnoži retke |
| `hierarchy_level` | Kriva razina hijerarhije dimenzije | Mjesec bez godine pa se zbroji i siječanj 2025.; kvartal umjesto mjeseca; tip dobavljača umjesto dobavljača |
| `misc` | Sve ostalo | Krivi broj ili redoslijed stupaca; krivo zaokruživanje; kriv LIMIT; pogrešno shvaćeno pitanje; model nije vratio SQL |

Pomoć pri kodiranju:

- `exec_error` sa `sqlstate` 42P01 ili 42703 (poruka *relation … does not exist* ili *column … does not exist*) je gotovo uvijek `schema_linking`, a 42601 (*syntax error*) je `invalid_sql`.
- `timeout` je najčešće `join`, jer nedostaje uvjet spajanja.
- Ako je u retku više pogrešaka, upiši onu koja prva čini odgovor pogrešnim.
- Tri ponavljanja istog modela, sheme i pitanja često imaju isti SQL. Sortiraj po `model`, `variant`, `qid`, pa takve retke kodiraš jednom i kopiraš.

**Tko kodira.** U radu treba napisati tko je kodirao. Ako kodiraju dvije osobe, svaka ispunjava svoju kopiju datoteke, a slaganje (Cohenov kappa) izračunaš s `python agreement.py errors_coded_A.csv errors_coded_B.csv`. Skripta ispiše i retke u kojima se kodovi razlikuju, da ih zajedno razriješite. Ako želiš, mogu napraviti i prvi prijedlog kategorija koji ti onda provjeriš i ispraviš. Tada ćemo to tako i opisati u radu.


## 10. Što mi poslati

Kad su svi modeli gotovi, zapakiraj i pošalji:

1. cijelu mapu `results`,
2. `results_tables.md`, `results_stats.md` i `paper_tables.md`,
3. kodiranu datoteku pogrešaka (`.csv` ili `.xlsx`),
4. verziju PostgreSQL-a (`psql --version`),
5. za svaki model: preko čega si ga pozvala (izravno ili preko OpenRoutera) i jesi li mijenjala neku postavku,
6. tko je kodirao pogreške.

U datotekama u mapi `results` nema API ključeva. Ključevi su samo u `postavke.ps1` / `postavke.sh`, a te datoteke ne šalji.

Ja onda iz toga upišem brojke u tablice 3–6, napišem 4. poglavlje, 5.1 i zaključak te uskladim sažetak.


## 11. Anonimni repozitorij za recenziju

U repozitorij ide mapa paketa bez `results/test.jsonl`, `postavke.ps1`, `postavke.sh` i `models.json`. Prije postavljanja pokreni:

```
python check_anonymity.py --words "Prezime,Fakultet,Grad"
```

Riječi koje traže tvoje ime i ustanovu upisuješ samo u naredbu (ili u lokalnu datoteku `anonymity_words.txt`, koja ne ide u repozitorij), jer sama skripta ide u repozitorij. Skripta traži i e-mail adrese, datoteke koje se ne smiju dijeliti i autora u metapodacima `.docx`/`.pdf` datoteka, pa njome provjeri i PDF rada: `python check_anonymity.py --words "..." ../rad.pdf`. Za recenziju koristi anonimnu poveznicu (npr. Anonymous GitHub, anonymous.4open.science). Ključ anonimizacije i izvorna baza nikad ne idu u repozitorij.


## Česti problemi

| Poruka | Rješenje |
|---|---|
| `psql` / `createdb` nije prepoznat | PostgreSQL `bin` nije u PATH-u, vidi 1. korak |
| `password authentication failed for user "postgres"` | Kriva lozinka u postavkama, ili postavke nisu učitane u ovom prozoru |
| `database "worldcist" already exists` | `dropdb worldcist` pa ponovno 3. korak |
| `data/store.csv: No such file or directory` | `psql` nije pokrenut iz mape paketa. Prebaci se u mapu i ponovi cijeli 3. korak |
| `ModuleNotFoundError: No module named 'psycopg2'` (ili `'openai'`) | `python -m pip install -r requirements.txt` |
| `KeyError: 'OPENAI_API_KEY'` (ili drugi ključ) | Ključ nije postavljen u ovom prozoru. Učitaj postavke |
| `Error code: 401` | Kriv ključ |
| `Error code: 402` ili poruka o kreditu | Nadoplati kredit pa pokreni istu naredbu |
| `Error code: 404` ili `model not found` | Kriv naziv modela ili kriv `--base-url` |
| `RateLimitError, waiting … s and retrying` | Nije greška, skripta čeka i nastavlja |
| Puno `no_sql`, `finish_reason` je `"length"` | Obriši `results/<model>.jsonl` i pokreni s `--max-tokens 32000` |
| Hrvatska slova su krivo prikazana u bazi | Baza nije u UTF-8. `dropdb worldcist` pa ponovi 3. korak točno s `createdb -E UTF8 -T template0 worldcist` |
| `validate_gold.py` ne završi s `ALL CONSISTENT` | Pošalji mi cijeli ispis |

Ako zapneš na nečemu čega ovdje nema, pošalji mi naredbu i cijelu poruku o pogrešci.


## Što je novo u ovoj verziji paketa (23. 11. 2026.)

- `check_setup.py`: provjera svega prije pokretanja modela, bez API poziva.
- `models.example.json` i `run_all.py`: svi modeli jednom naredbom, s istim postavkama u probnom i punom prolazu.
- `stats.py`: intervali pouzdanosti, McNemar po modelu, GEE regresija, odrezani odgovori i Tablice 3–6 u obliku za rad (`paper_tables.md`); `--coded` dodaje ručne kategorije u Tablicu 6.
- `agreement.py`: Cohenov kappa za dva kodera.
- `check_anonymity.py`: provjera paketa i PDF-a prije slanja recenzentima.
- `reader_role.sql` i varijabla `WORLDCIST_READER_ROLE`: neobavezna uloga koja čita samo tri sheme.
- `tests/test_core.py`: testovi bodovanja, izdvajanja SQL-a, McNemarova testa i kappe.
- `.gitignore` za repozitorij.

## Što se mijenjalo u odnosu na prvu verziju paketa

- 60 pitanja umjesto 30 (Q01–Q20 jednostavna, Q21–Q40 srednja, Q41–Q60 teška).
- Ograničenje izlaza je 16.000 tokena umjesto 2.000, da se modelima koji razmišljaju ne odreže odgovor. Rad je usklađen.
- `run_experiment.py`: ponavlja pozive nakon ograničenja broja poziva i pogrešaka poslužitelja; stane nakon 5 neuspjelih poziva zaredom; ima `--questions` za probni prolaz i `--extra` za posebne postavke; zapisuje poslane postavke i `finish_reason`.
- `analyze.py`: dodana tablica *Run details*; u datoteci za kodiranje su sad i tekst pitanja i referentni upit.
- SQL skripte postavljaju UTF-8 i staju na prvoj pogrešci.

## Rezultati pokretanja od 27. 11. 2026. i skripte za analizu

- `results/`, `logs/`: sirovi izlazi 3.780 pokretanja; `results_tables.md`, `results_stats.md`, `paper_tables.md`.
- `precode_errors.py` daje PRIJEDLOG kategorija pogrešaka u `errors_precoded.csv` (stupac `rule` kaže zašto). Dvije nove podvrste kategorije misc: `zero_fill` (dodane prazne grupe s nulom) i `returns_excluded` (izostavljeni povrati kod "prodano"). Pregledaj i ispravi stupac s kategorijom, pa ponovno pokreni `python stats.py --coded errors_precoded.csv`.
- `verify_alt.py` provjerava povrate izvršavanjem, `verify_paper_numbers.py` ponovno računa brojke iz rada.
- `inspect_q.py Q04 datavault` pokazuje pitanje, točan upit i najčešće pogrešne upite.
