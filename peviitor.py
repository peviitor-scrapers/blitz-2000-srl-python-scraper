"""Helper pentru API-ul peviitor.ro.

Functii pentru:
  - citirea joburilor deja publicate pentru un CIF;
  - verificarea URL-urilor (un job expirat da 404/410);
  - stergerea joburilor care nu mai exista in sursa.

Toate cererile folosesc numai API-ul public al peviitor.ro, fara autentificare.
"""

import json
import urllib.error
import urllib.request

API_BASE = "https://api.peviitor.ro/v1"
TIMEOUT = 30


def _request(url, method="GET", payload=None, user_agent="peviitor-scraper"):
    data = None
    headers = {"User-Agent": user_agent}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.status, response.read().decode("utf-8", "replace")


def existing_jobs(cif, user_agent="peviitor-scraper"):
    """Joburile publicate deja pe peviitor pentru CIF-ul dat."""
    try:
        _, body = _request(
            f"{API_BASE}/scraper/jobs/?cif={cif}&rows=500",
            user_agent=user_agent,
        )
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return []
        raise
    try:
        payload = json.loads(body)
    except ValueError:
        return []
    docs = payload.get("data") or []
    return [doc for doc in docs if isinstance(doc, dict) and doc.get("url")]


def job_url_status(url, user_agent="peviitor-scraper"):
    """Codul HTTP pentru un URL de job (0 daca cererea a esuat)."""
    request = urllib.request.Request(url, headers={"User-Agent": user_agent})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            return response.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except (urllib.error.URLError, OSError, ValueError):
        return 0


def stale_urls(existing, fresh_urls, prefixes):
    """URL-urile existente, din sursa noastra, care nu mai apar in sursa."""
    prefixes = tuple(prefixes)
    return [
        str(doc["url"])
        for doc in existing
        if str(doc.get("url") or "").startswith(prefixes)
        and str(doc.get("url")) not in fresh_urls
    ]


def delete_job(url, user_agent="peviitor-scraper"):
    """Sterge un job din peviitor dupa URL (idempotent)."""
    try:
        _request(
            f"{API_BASE}/scraper/jobs/delete/",
            method="DELETE",
            payload={"url": url},
            user_agent=user_agent,
        )
        return True
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return True
        raise


def cleanup_stale(cif, fresh_urls, prefixes, user_agent="peviitor-scraper",
                  dry_run=False, verify=False):
    """Sterge joburile din sursa noastra care nu mai exista in sursa curenta.

    Se apeleaza numai dupa ce citirea sursei a reusit, ca o eroare temporara
    de retea sa nu goleasca joburile valide din peviitor.

    Cu verify=True se verifica si URL-urile inca listate: unul care raspunde
    404/410 este considerat expirat chiar daca sursa il mai afiseaza.
    """
    existing = existing_jobs(cif, user_agent)
    stale = stale_urls(existing, fresh_urls, prefixes)
    if verify:
        prefixes = tuple(prefixes)
        for doc in existing:
            url = str(doc.get("url") or "")
            if not url.startswith(prefixes) or url in stale:
                continue
            if job_url_status(url, user_agent) in (404, 410):
                stale.append(url)
    if dry_run:
        return stale, []
    deleted, failed = [], []
    for url in stale:
        try:
            delete_job(url, user_agent)
            deleted.append(url)
        except (urllib.error.URLError, OSError, ValueError) as exc:
            failed.append((url, str(exc)))
    return deleted, failed
