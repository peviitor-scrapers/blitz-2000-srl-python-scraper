# Contributing

## Rulare locală

```bash
python -m unittest discover -s tests -v
python -m scraper.index               # dry-run
python -m scraper.index --upload      # publicare în peviitor
```

Nu sunt necesare dependențe externe (Python 3.9+).

## Structura

- `scraper/` — codul: `index.py` (orchestrare), `anaf.py` (sursa ANOFM),
  `api.py` (API-ul peviitor), `job_validator.py` + `validate_jobs.py`
  (verificare/ștergere joburi expirate), `markdown_generator.py` (`docs/`).
- `scraper/config/company.json` — identitatea firmei (sursa unică de adevăr).
- `scraper/config/scraper.json` — sursa, prefixul URL-urilor, limite.
- `tests/` — teste unitare și de consistență (fără rețea).
- `docs/` — pagina GitHub Pages generată.
- `ai/` — note pentru mentenanță cu ajutorul agenților AI.

## Reguli

- Nu modifica manual `docs/jobs.md`, `docs/company.json` sau `docs/index.html`;
  sunt regenerate de scraper.
- Ștergerea joburilor se face numai pentru URL-urile de sub
  `jobDetailsPrefix`, ca să nu fie afectate joburile altor surse pe același CIF.
- Orice modificare de cod trebuie să treacă `python -m unittest discover -s tests`.
- Nu commit-a date personale, token-uri sau fișiere de cache.
