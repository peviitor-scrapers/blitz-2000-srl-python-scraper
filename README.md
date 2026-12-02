# blitz-2000-srl-python-scraper

Scraper Python pentru joburile **BLITZ 2000 S.R.L.** (CIF `12349323`), trimise catre
[peviitor.ro](https://peviitor.ro).

Sursa: https://www.bestjobs.eu/company-profile/blitz (profilul de angajator BestJobs).
Vechiul https://www.bestjobs.ro/companie/blitz-2000 face redirect si returneaza 404.

Repo dedicat deoarece runnerul central nu livreaza joburile acestei firme in API
(`/v1/scraper/jobs/?cif=12349323` -> 404 la data verificarii).

La fiecare rulare cu `--upload`, joburile publicate anterior din aceeasi sursa care
nu mai apar in listarea curenta sunt sterse prin `DELETE /v1/scraper/jobs/delete/`.

## Rulare

```bash
python scraper.py            # dry run
python scraper.py --upload   # trimite joburile catre API
```

Workflow-ul `.github/workflows/scrape.yml` ruleaza zilnic si la `workflow_dispatch`.
