#!/usr/bin/env python3
"""Scraper pentru BLITZ 2000 S.R.L. (CIF 12349323) - peviitor.ro.

Sursa: profilul de angajator BestJobs https://www.bestjobs.eu/company-profile/blitz
(vechiul https://www.bestjobs.ro/companie/blitz-2000 face redirect spre
bestjobs.eu si returneaza 404; de aceea nu mai este folosit).

Repo dedicat deoarece runnerul central BestJobs nu livreaza joburile acestei
firme (GET /v1/scraper/jobs/?cif=12349323 -> 404 la data verificarii).

Pagina de profil este randata cu React Server Components: lista de joburi
active se afla in payload-ul `self.__next_f.push(...)` sub cheia jobsData.
Daca pagina nu poate fi citita sau formatul se schimba, scraperul raporteaza
sursa indisponibila si NU sterge joburile existente.

Dupa fiecare rulare cu --upload, joburile publicate anterior din aceeasi sursa
care nu mai apar in listarea curenta sunt sterse prin
DELETE /v1/scraper/jobs/delete/. Asa dispare si anuntul expirat.
"""

import argparse
import html as H
import json
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone

import peviitor

CIF = "12349323"
COMPANY = "BLITZ 2000 S.R.L."
SOURCE = "https://www.bestjobs.eu/company-profile/blitz"
JOB_URL = "https://www.bestjobs.eu/loc-de-munca/{}"
UPLOAD_URL = "https://api.peviitor.ro/v1/scraper/jobs/upload/"
USER_AGENT = "blitz-2000-srl-python-scraper"
PREFIXES = ("https://www.bestjobs.eu/loc-de-munca/", "https://www.bestjobs.ro/loc-de-munca/")

SCRIPT_RE = re.compile(r"<script[^>]*>([\s\S]*?)</script>", re.I)
PUSH_RE = re.compile(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)')


def fetch(url):
    """Continutul paginii sau None daca sursa nu poate fi citita."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read().decode("utf-8", "replace")
    except (urllib.error.HTTPError, urllib.error.URLError, OSError, ValueError) as exc:
        print(f"AVERTISMENT: sursa indisponibila ({url}): {exc}")
        return None


def clean(text):
    return H.unescape(" ".join(str(text or "").split())).strip()


def rsc_payload(page):
    """Textul RSC reconstruit din scripturile self.__next_f.push."""
    parts = []
    for script in SCRIPT_RE.findall(page):
        for literal in PUSH_RE.findall(script):
            try:
                parts.append(json.loads(literal))
            except ValueError:
                continue
    return "".join(parts)


def json_object(text, start):
    """Obiectul JSON care incepe la pozitia `start` (acolade echilibrate)."""
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]
    return None


def find_jobs():
    """Joburile active sau None daca sursa nu poate fi citita."""
    page = fetch(SOURCE)
    if page is None:
        return None
    payload = rsc_payload(page)
    marker = payload.find('"jobsData"')
    if marker < 0:
        print("AVERTISMENT: jobsData lipseste din pagina - format schimbat, nu stergem nimic.")
        return None
    start = payload.find("{", marker)
    if start < 0:
        return None
    raw = json_object(payload, start)
    if raw is None:
        return None
    try:
        data = json.loads(raw)
    except ValueError:
        print("AVERTISMENT: jobsData nu a putut fi parsat - nu stergem nimic.")
        return None
    jobs, seen = [], set()
    for item in data.get("items") or []:
        if not isinstance(item, dict):
            continue
        title = clean(item.get("title"))
        slug = clean(item.get("slug"))
        if not title or not slug or slug in seen:
            continue
        if item.get("active") is False:
            continue
        seen.add(slug)
        locations = []
        for loc in item.get("locations") or []:
            name = clean(loc.get("name") if isinstance(loc, dict) else loc)
            name = re.sub(r",\s*Rom[aâ]nia$", "", name)
            if name and name not in locations:
                locations.append(name)
        workmode = "on-site" if item.get("workMode") in (None, "onsite") else "remote"
        jobs.append({
            "title": title,
            "url": JOB_URL.format(slug),
            "location": locations,
            "workmode": workmode,
            "date": "",
        })
    return jobs


def build_job(job, scraped_at):
    locations = job.get("location") or []
    if isinstance(locations, str):
        locations = [locations]
    return {
        "url": job["url"],
        "title": job["title"],
        "company": COMPANY,
        "cif": CIF,
        "location": locations or [COMPANY],
        "workmode": job.get("workmode") or "on-site",
        "date": scraped_at,
        "status": "scraped",
    }


def upload(jobs):
    body = json.dumps(jobs, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        UPLOAD_URL, data=body, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8", "replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--upload", action="store_true")
    do_upload = parser.parse_args().upload
    scraped_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"Sursa: {SOURCE}")
    jobs = find_jobs()
    if jobs is None:
        print("Sursa indisponibila - joburile existente raman neatinse.")
        return
    print(f"Joburi gasite: {len(jobs)}")
    for job in jobs:
        print(f"  - {job['title']} | {job['url']}")
    payload = [build_job(job, scraped_at) for job in jobs]
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    fresh = {job["url"] for job in jobs}
    if do_upload:
        if payload:
            print("Uploading...")
            print(upload(payload))
        else:
            print("No jobs found - nothing to upload.")
        deleted, failed = peviitor.cleanup_stale(
            CIF, fresh, PREFIXES, USER_AGENT, verify=True
        )
        print(f"Joburi expirate sterse: {len(deleted)}")
        for url in deleted:
            print(f"  - {url}")
        for url, error in failed:
            print(f"  ! {url}: {error}")
    else:
        stale, _ = peviitor.cleanup_stale(CIF, fresh, PREFIXES, USER_AGENT,
                                           dry_run=True, verify=True)
        print(f"DRY RUN - nothing was sent. Joburi expirate care ar fi sterse: {len(stale)}")
        for url in stale:
            print(f"  - {url}")


if __name__ == "__main__":
    main()
