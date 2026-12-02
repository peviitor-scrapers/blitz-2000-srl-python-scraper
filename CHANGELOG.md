# Changelog

Toate modificările notabile ale proiectului sunt documentate aici.
Formatul urmează [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.0.0] - 2026-12-02

### Changed

- Restructurare conform `18-scraper-components.md`: cod în `scraper/`
  (`index.py`, `bestjobs.py`, `api.py`, `job_validator.py`, `validate_jobs.py`,
  `markdown_generator.py`, `recover.py`, `config/`), teste, `docs/`, `ai/`.
- Workflow-uri separate: `job-seeker-ro-spider.yml`, `automation-testing.yml`,
  `job-deep-validate.yml`, `automation-template-sync-check.yml`,
  `job-recovery-from-disaster.yml`.

### Added

- Ștergerea automată a joburilor expirate sau dispărute din sursă, limitată la
  prefixele BestJobs ale acestei firme.
- Validare `head`/`content` prin `python -m scraper.validate_jobs`.
- Pagina de prezentare `docs/index.html`, generată împreună cu `docs/jobs.md`.

## [1.1.0] - 2026-12-01

### Fixed

- Sursa veche `bestjobs.ro/companie/blitz-2000` redirecta spre `bestjobs.eu` și
  returna `404`. Scraperul citește acum profilul
  `bestjobs.eu/company-profile/blitz` (payload RSC `jobsData`).
- Jobul expirat „Manager de Vanzari” nu mai rămâne publicat; API-ul are jobul
  activ „Consultant vanzari / inchirieri”.
- Sursa indisponibilă este tratată ca „nu șterge nimic”.

## [1.0.0] - 2026-11-30

### Added

- Scraper Python pentru BLITZ 2000 S.R.L. (CIF `12349323`), sursa BestJobs.
- Publicare în peviitor și workflow zilnic.
