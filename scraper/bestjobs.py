"""Citirea joburilor active din profilul BestJobs al BLITZ 2000 S.R.L.

Profilul https://www.bestjobs.eu/company-profile/blitz este randat cu React
Server Components: lista de joburi active se afla in payload-ul
`self.__next_f.push(...)`, sub cheia `jobsData`.

Vechiul https://www.bestjobs.ro/companie/blitz-2000 face redirect spre
bestjobs.eu si returneaza 404, de aceea nu mai este folosit.

Daca pagina nu poate fi citita sau formatul se schimba, `find_jobs()` intoarce
`None`, iar apelantul nu modifica joburile existente.
"""

import html as H
import json
import re
import urllib.error
import urllib.request

from .config import scraper_config

SOURCE = scraper_config["sourceUrl"]
JOB_URL = scraper_config["jobUrlTemplate"]
USER_AGENT = scraper_config["userAgent"]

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
