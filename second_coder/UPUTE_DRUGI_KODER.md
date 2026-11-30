# Provjera kodiranja drugim koderom (oko 1 sat)

Cilj: neovisno kodirati uzorak neuspjelih pokretanja i izračunati slaganje (Cohenov kappa) s postojećim kodiranjem u `errors_precoded.csv`. Time se uklanja prigovor "kodiranje je radio samo jedan koder".

## Uzorak
`coding_sample.csv` ima **59 redaka**: svih 39 neuspjeha koji nisu druga čitanja i 20 nasumično odabranih od 169 drugih čitanja (sjeme 2027). Redovi su izmiješani, a stupac kategorije je prazan. **Ne otvaraj `errors_precoded.csv` dok ne završiš**, inače kodiranje nije neovisno.

## Kategorije (upiši točno jednu oznaku u stupac `error_category (fill in)`)
| Oznaka | Kada |
|---|---|
| `returns_excluded` | upit izostavlja retke povrata (npr. `quantity > 0`), a ground truth ih broji |
| `zero_fill` | upit vraća ground-truth retke plus prazne grupe s nulom ili NULL mjerom |
| `schema_linking` | kriva tablica ili stupac (npr. godina tražena u tablici mjeseci) |
| `join` | krivo ili nedostajuće spajanje, uvjet spajanja |
| `group_by` | kriva ili nedostajuća grupacija |
| `nesting` | greška u podupitu ili skupovnoj operaciji |
| `invalid_sql` | upit se ne može izvršiti zbog sintakse, uključujući višak ograde koda i nedefinirani alijas |
| `fan_out` | dvostruko brojanje zbog spajanja na krivoj granularnosti |
| `hierarchy_level` | grupira ili filtrira na krivoj razini hijerarhije |
| `misc` | ništa od navedenog (npr. prazan odgovor, tekst prije SQL-a) |

Uz svaki red imaš pitanje, generirani SQL, ground-truth SQL, status i poruku greške.

## Izračun
Spremi ispunjenu datoteku kao `second_coder/coding_sample_filled.csv` (CSV ili XLSX) i pokreni u mapi repozitorija:

```
python agreement.py errors_precoded.csv second_coder/coding_sample_filled.csv
```

Skripta ispiše broj redaka, postotak slaganja, Cohenov kappa i popis neslaganja. Pošalji mi ispis i u rad ću upisati rečenicu (predložak je u NAPOMENE_V5.md, točka D1).
