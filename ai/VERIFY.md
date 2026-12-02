# VERIFY — checklist înainte de push

1. `python -m unittest discover -s tests -v` trece.
2. `python -m scraper.index` (dry-run) listează joburile așteptate.
3. `python -m scraper.validate_jobs --mode content --dry-run` nu raportează
   erori de rețea și marchează ca `EXPIRED` doar anunțurile chiar expirate.
4. `docs/company.json` are CIF-ul `12349323`.
5. `scraper/config/company.json` are `scraperFile` către
   `actions/workflows/job-seeker-ro-spider.yml`.
6. `git status` nu conține `__pycache__`, `.env`, token-uri sau date personale.
7. După `--upload`, verifică:
   `https://api.peviitor.ro/v1/scraper/jobs/?cif=12349323&rows=500`.
