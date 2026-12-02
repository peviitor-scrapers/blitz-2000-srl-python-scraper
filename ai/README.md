# Note pentru mentenanță (AI)

## Identitate

- Firmă: **BLITZ 2000 S.R.L.**, CIF `12349323`, brand **BLITZ**.
- Sursă: profilul BestJobs `https://www.bestjobs.eu/company-profile/blitz`.
  Vechiul `bestjobs.ro/companie/blitz-2000` face redirect și dă `404`.
- Profilul este randat cu React Server Components; lista de joburi active este
  în payload-ul `self.__next_f.push(...)`, cheia `jobsData`.

## Fișiere

| Fișier | Rol |
| --- | --- |
| `scraper/config/company.json` | identitatea firmei (sursa unică de adevăr) |
| `scraper/config/scraper.json` | sursa, prefixele URL, limita de 180 de zile |
| `scraper/bestjobs.py` | citirea profilului BestJobs |
| `scraper/api.py` | upload, ștergere, citire joburi și companie |
| `scraper/index.py` | orchestrare + regenerarea `docs/` |
| `scraper/validate_jobs.py` | verificare/ștergere joburi expirate |
| `scraper/recover.py` | refacerea companiei în company core |

## Comenzi utile

```bash
python -m unittest discover -s tests -v
python -m scraper.index --upload
python -m scraper.validate_jobs --mode content --dry-run
python -m scraper.recover --dry-run
curl -s "https://api.peviitor.ro/v1/scraper/jobs/?cif=12349323&rows=500"
```

## Reguli

- Nu șterge joburi din afara prefixelor
  `https://www.bestjobs.eu/loc-de-munca/` și
  `https://www.bestjobs.ro/loc-de-munca/`.
- Dacă profilul BestJobs este indisponibil sau `jobsData` lipsește, scraperul
  iese cu eroare și **nu** atinge joburile existente.
- Nu include nume de persoane, telefoane personale sau date din CV-uri.
- Jobul „Manager de Vanzari” a fost expirat în BestJobs; jobul activ este
  „Consultant vanzari / inchirieri”.
