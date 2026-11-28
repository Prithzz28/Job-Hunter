"""Job sources. Each source takes (profile, cfg) and returns a list of job dicts.

Free, no key: Greenhouse, Lever, Ashby, SmartRecruiters (company career boards),
Remotive, RemoteOK, Himalayas, Jobicy, Arbeitnow, Internshala (India).
Optional keys: JSearch / OpenWeb Ninja (LinkedIn, Indeed, Glassdoor, Naukri... via
Google Jobs) and Adzuna (16 countries).
"""
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor

import requests

from . import __version__
from .taxonomy import COUNTRIES, LEVELS, ROLES
from .textutil import strip_html

UA = {"User-Agent": f"Mozilla/5.0 (compatible; job-hunter/{__version__}; open-source job search script)"}
TIMEOUT = 20
VERBOSE = False


def log(msg):
    print(msg, flush=True)


def warn(msg):
    if VERBOSE:
        log("  " + msg)


def get(url, timeout=TIMEOUT, **kw):
    r = requests.get(url, headers={**UA, **kw.pop("headers", {})}, timeout=timeout, **kw)
    r.raise_for_status()
    return r


def job(source, title, company, location, url, description="", remote=False, posted=None,
        job_type="", ppo_hint=False, stipend="", detail=None):
    return {
        "source": source, "title": strip_html(title or ""), "company": (company or "").strip(),
        "location": (location or "").strip(), "url": url or "", "description": description or "",
        "remote": bool(remote), "posted": posted, "job_type": job_type or "", "ppo_hint": ppo_hint,
        "stipend": stipend or "", "_detail": detail,
    }


def _pool(fn, items, workers=8):
    with ThreadPoolExecutor(workers) as ex:
        return [j for lst in ex.map(fn, items) for j in lst]


def _role_values(profile, key):
    """Union of a field across the candidate's role families, best role first."""
    out = []
    for r in profile.roles:
        for v in ROLES.get(r, {}).get(key, []):
            if v not in out:
                out.append(v)
    return out


def search_terms(profile, limit=4):
    """Keyword queries for search-style sources, built from the candidate's roles."""
    terms = _role_values(profile, "queries") + list(profile.custom_titles)
    terms = list(dict.fromkeys(profile.custom_titles + terms))  # custom titles first
    prefix = "intern" if profile.student else {"entry": "junior", "senior": "senior", "lead": "lead"}.get(profile.level, "")
    out = []
    for t in terms[:limit]:
        if profile.student:
            out.append(f"{t} intern")
        elif prefix:
            out.append(f"{prefix} {t}")
        else:
            out.append(t)
    return out


# ------------------------------------------------------------------ company career boards

def src_greenhouse(profile, cfg):
    def one(slug):
        try:
            jobs = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs").json().get("jobs", [])
        except Exception as e:
            warn(f"greenhouse {slug}: {e}")
            return []
        out = []
        for j in jobs:
            loc = (j.get("location") or {}).get("name", "")
            url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs/{j.get('id')}"
            out.append(job("Greenhouse", j.get("title"), j.get("company_name") or slug.title(), loc,
                           j.get("absolute_url"), remote="remote" in loc.lower(), posted=j.get("updated_at"),
                           detail=("greenhouse", url)))
        return out
    return _pool(one, cfg["company_boards"].get("greenhouse", []))


def src_lever(profile, cfg):
    def one(slug):
        try:
            data = get(f"https://api.lever.co/v0/postings/{slug}?mode=json").json()
        except Exception as e:
            warn(f"lever {slug}: {e}")
            return []
        out = []
        for j in data if isinstance(data, list) else []:
            cat = j.get("categories") or {}
            loc = ", ".join(cat.get("allLocations") or [cat.get("location") or ""])
            desc = " ".join(filter(None, [j.get("descriptionPlain"), j.get("additionalPlain")] +
                                   [strip_html(l.get("content", "")) for l in j.get("lists") or []]))
            out.append(job("Lever", j.get("text"), slug.title(), loc, j.get("hostedUrl"), desc,
                           remote=j.get("workplaceType") == "remote", posted=j.get("createdAt"),
                           job_type=cat.get("commitment", "")))
        return out
    return _pool(one, cfg["company_boards"].get("lever", []))


def src_ashby(profile, cfg):
    def one(slug):
        try:
            data = get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}").json()
        except Exception as e:
            warn(f"ashby {slug}: {e}")
            return []
        out = []
        for j in data.get("jobs", []):
            locs = [j.get("location") or ""] + [s.get("location", "") for s in j.get("secondaryLocations") or []]
            out.append(job("Ashby", j.get("title"), slug.title(), ", ".join(filter(None, locs)), j.get("jobUrl"),
                           j.get("descriptionPlain", ""), remote=j.get("isRemote"), posted=j.get("publishedAt"),
                           job_type=j.get("employmentType", "")))
        return out
    return _pool(one, cfg["company_boards"].get("ashby", []))


def src_smartrecruiters(profile, cfg):
    def one(company):
        out, offset = [], 0
        while offset < 500:
            params = {"limit": 100, "offset": offset}
            if profile.country:
                params["country"] = profile.country
            try:
                d = get(f"https://api.smartrecruiters.com/v1/companies/{company}/postings", params=params).json()
            except Exception as e:
                warn(f"smartrecruiters {company}: {e}")
                break
            for j in d.get("content", []):
                loc = j.get("location") or {}
                out.append(job("SmartRecruiters", j.get("name"), (j.get("company") or {}).get("name", company),
                               loc.get("fullLocation") or loc.get("city", ""),
                               f"https://jobs.smartrecruiters.com/{company}/{j.get('id')}",
                               f"{(j.get('experienceLevel') or {}).get('label', '')} "
                               f"{(j.get('function') or {}).get('label', '')}",
                               remote=loc.get("remote"), posted=j.get("releasedDate"),
                               job_type=(j.get("typeOfEmployment") or {}).get("label", ""),
                               detail=("smartrecruiters",
                                       f"https://api.smartrecruiters.com/v1/companies/{company}/postings/{j.get('id')}")))
            offset += 100
            if offset >= d.get("totalFound", 0):
                break
        return out
    return _pool(one, cfg["company_boards"].get("smartrecruiters", []), workers=4)


def fill_descriptions(jobs):
    """Some list APIs omit descriptions; fetch them only for shortlisted jobs."""
    def fill(j):
        kind, url = j.pop("_detail", None) or (None, None)
        if not kind or len(j["description"]) > 200:
            return j
        try:
            d = get(url).json()
            if kind == "greenhouse":
                j["description"] = strip_html(d.get("content", ""))
            elif kind == "smartrecruiters":
                secs = ((d.get("jobAd") or {}).get("sections") or {})
                j["description"] += " " + " ".join(strip_html((v or {}).get("text", "")) for v in secs.values())
        except Exception:
            pass
        return j
    with ThreadPoolExecutor(8) as ex:
        return list(ex.map(fill, jobs))


# ------------------------------------------------------------------ remote job boards

def src_remotive(profile, cfg):
    out = []
    for cat in _role_values(profile, "remotive")[:4] or ["software-development"]:
        try:
            for j in get("https://remotive.com/api/remote-jobs", params={"category": cat}).json().get("jobs", []):
                out.append(job("Remotive", j.get("title"), j.get("company_name"),
                               j.get("candidate_required_location") or "Worldwide", j.get("url"),
                               strip_html(j.get("description")) + " " + " ".join(j.get("tags") or []),
                               remote=True, posted=j.get("publication_date"), job_type=j.get("job_type", "")))
        except Exception as e:
            warn(f"remotive {cat}: {e}")
    return out


def src_remoteok(profile, cfg):
    try:
        data = get("https://remoteok.com/api").json()[1:]
    except Exception as e:
        warn(f"remoteok: {e}")
        return []
    return [job("RemoteOK", j.get("position"), j.get("company"), j.get("location") or "Worldwide", j.get("url"),
                strip_html(j.get("description")) + " " + " ".join(j.get("tags") or []),
                remote=True, posted=j.get("date")) for j in data if isinstance(j, dict)]


def _himalayas_job(j):
    locs = j.get("locationRestrictions") or []
    return job("Himalayas", j.get("title"), j.get("companyName"), ", ".join(locs) if locs else "Worldwide",
               j.get("applicationLink") or j.get("guid"),
               strip_html(j.get("description") or j.get("excerpt")) + " " + " ".join(j.get("seniority") or []),
               remote=True, posted=j.get("pubDate"), job_type=j.get("employmentType", ""))


def src_himalayas(profile, cfg):
    out = []
    for q in search_terms(profile, limit=4):
        q = q.replace(" intern", "").replace("junior ", "").replace("senior ", "").replace("lead ", "")
        for page in (1, 2):
            try:
                d = get("https://himalayas.app/jobs/api/search", params={"q": q, "page": page}).json()
            except Exception as e:
                warn(f"himalayas '{q}': {e}")
                break
            jobs = d.get("jobs", [])
            out += [_himalayas_job(j) for j in jobs]
            if len(jobs) < 20:
                break
    return out


def src_jobicy(profile, cfg):
    out = []
    for ind in _role_values(profile, "jobicy")[:3] or ["dev"]:
        try:
            d = get("https://jobicy.com/api/v2/remote-jobs", params={"count": 100, "industry": ind}).json()
        except Exception as e:
            warn(f"jobicy {ind}: {e}")
            continue
        for j in d.get("jobs", []):
            jt = j.get("jobType")
            out.append(job("Jobicy", j.get("jobTitle"), j.get("companyName"), j.get("jobGeo") or "Anywhere",
                           j.get("url"), strip_html(j.get("jobDescription") or j.get("jobExcerpt")) + " " +
                           str(j.get("jobLevel", "")), remote=True, posted=j.get("pubDate"),
                           job_type=" ".join(jt) if isinstance(jt, list) else (jt or "")))
    return out


def src_arbeitnow(profile, cfg):
    """Europe-focused board (mostly Germany); used for European candidates or when remote is OK."""
    europe = "europe" in COUNTRIES.get(profile.country, {}).get("region", [])
    if not europe and not profile.remote:
        return []
    out = []
    for page in range(1, 4):
        try:
            d = get("https://www.arbeitnow.com/api/job-board-api", params={"page": page}).json()
        except Exception as e:
            warn(f"arbeitnow p{page}: {e}")
            break
        for j in d.get("data", []):
            if not europe and not j.get("remote"):
                continue
            out.append(job("Arbeitnow", j.get("title"), j.get("company_name"), j.get("location"), j.get("url"),
                           strip_html(j.get("description")) + " " + " ".join(j.get("tags") or []),
                           remote=j.get("remote"), posted=j.get("created_at"),
                           job_type=" ".join(j.get("job_types") or [])))
    return out


# ------------------------------------------------------------------ India: Internshala

def src_internshala(profile, cfg):
    """Internshala category pages (allowed by their robots.txt). India + students/entry only."""
    if profile.country != "in" or not (profile.student or profile.level == "entry"):
        return []
    slugs = cfg.get("internshala_categories")
    if not slugs:
        base = _role_values(profile, "internshala")[:5]
        fix = {"bengaluru": "bangalore", "gurugram": "gurgaon", "new delhi": "delhi", "mysuru": "mysore"}
        cities = [fix.get(c, c).replace(" ", "-") for c in profile.cities if c][:2]
        slugs = []
        for b in base:
            slugs += [f"{b}-internship-in-{c}" for c in cities]
            slugs.append(f"{b}-internship")
            if profile.remote:
                slugs.append(f"work-from-home-{b}-internships")
    pages = int(cfg.get("internshala_pages", 1))
    card_re = re.compile(r'<div class="container-fluid individual_internship(.*?)(?=<div class="container-fluid '
                         r'individual_internship|<div id="pagination)', re.S)
    out = []
    for cat in dict.fromkeys(slugs):
        for page in range(1, pages + 1):
            url = f"https://internshala.com/internships/{cat}/" + (f"page-{page}/" if page > 1 else "")
            try:
                h = get(url).text
            except Exception as e:
                warn(f"internshala {cat} p{page}: {e}")
                break
            cards = card_re.findall(h)
            if not cards:
                break
            for c in cards:
                href = re.search(r"data-href='([^']+)'", c)
                title = re.search(r'class="job-title-href"[^>]*>(.*?)</a>', c, re.S)
                comp = re.search(r'<p class="company-name">\s*(.*?)\s*</p>', c, re.S)
                locs = re.findall(r'<div class="row-1-item locations">(.*?)</div>', c, re.S)
                stipend = re.search(r"<span class='stipend'>(.*?)</span>", c, re.S)
                about = re.search(r'<div class="about_job">.*?<div class="text">\s*(.*?)\s*</div>', c, re.S)
                skills = re.findall(r"<div class='job_skill'>(.*?)</div>", c)
                ppo = re.search(r'class="ppo_status".*?<span>(.*?)</span>\s*</div>', c, re.S)
                if not (href and title):
                    continue
                loc = strip_html(locs[0]) if locs else ""
                desc = (strip_html(about.group(1)) if about else "") + " Skills: " + \
                    ", ".join(strip_html(s) for s in skills)
                if ppo:
                    desc += " " + strip_html(ppo.group(1))
                if loc and "india" not in loc.lower() and "work from home" not in loc.lower():
                    loc += ", India"
                out.append(job("Internshala", strip_html(title.group(1)), strip_html(comp.group(1)) if comp else "",
                               loc or "India", "https://internshala.com" + href.group(1), desc,
                               remote="work from home" in loc.lower() or cat.startswith("work-from-home"),
                               job_type="Internship", ppo_hint=bool(ppo),
                               stipend=strip_html(stipend.group(1)) if stipend else ""))
            time.sleep(1.0)  # be polite
    return out


# ------------------------------------------------------------------ keyed sources

def src_adzuna(profile, cfg):
    """Free key from https://developer.adzuna.com (ADZUNA_APP_ID / ADZUNA_APP_KEY)."""
    aid, akey = os.environ.get("ADZUNA_APP_ID"), os.environ.get("ADZUNA_APP_KEY")
    if not (aid and akey) or not COUNTRIES.get(profile.country, {}).get("adzuna"):
        return []
    out = []
    wheres = [c for c in profile.cities[:2]] or [""]
    for what in search_terms(profile, limit=3):
        for where in wheres:
            try:
                d = get(f"https://api.adzuna.com/v1/api/jobs/{profile.country}/search/1",
                        params={"app_id": aid, "app_key": akey, "what": what, "where": where,
                                "results_per_page": 50, "max_days_old": cfg["max_age_days"]}).json()
            except Exception as e:
                warn(f"adzuna {what}/{where}: {e}")
                continue
            for j in d.get("results", []):
                out.append(job("Adzuna", j.get("title"), (j.get("company") or {}).get("display_name"),
                               (j.get("location") or {}).get("display_name", "") + ", " + COUNTRIES[profile.country]["name"],
                               j.get("redirect_url"), strip_html(j.get("description")), posted=j.get("created"),
                               job_type=j.get("contract_time", "")))
    return out


def src_jsearch(profile, cfg):
    """LinkedIn, Indeed, Glassdoor, Naukri and more via Google Jobs.
    Key from https://www.openwebninja.com/api/jsearch (OPENWEBNINJA_API_KEY)."""
    key = os.environ.get("OPENWEBNINJA_API_KEY")
    if not key:
        return []
    queries = []
    country = COUNTRIES.get(profile.country, {}).get("name", "")
    for t in search_terms(profile, limit=cfg.get("jsearch_queries", 3)):
        for c in profile.cities[:2] or [country]:
            queries.append(f"{t} in {c.title()}" if c else t)
        if profile.remote:
            queries.append(f"{t} remote")
    out = []
    for q in dict.fromkeys(queries):
        params = {"query": q, "date_posted": "month", "num_pages": 1}
        if profile.country:
            params["country"] = profile.country
        try:
            d = get("https://api.openwebninja.com/jsearch/search-v2", headers={"X-API-Key": key}, params=params,
                    timeout=60).json()   # live Google Jobs search: slow
        except Exception as e:
            warn(f"jsearch '{q}': {e}")
            continue
        data = d.get("data") or {}
        for j in (data.get("jobs", []) if isinstance(data, dict) else data):
            out.append(job("JSearch/" + (j.get("job_publisher") or "web"), j.get("job_title"), j.get("employer_name"),
                           ", ".join(filter(None, [j.get("job_city"), j.get("job_state"),
                                                   COUNTRIES.get((j.get("job_country") or "").lower(), {}).get(
                                                       "name", j.get("job_country"))])),
                           j.get("job_apply_link"), j.get("job_description"), remote=j.get("job_is_remote"),
                           posted=j.get("job_posted_at_datetime_utc"), job_type=j.get("job_employment_type", "")))
    return out


SOURCES = {
    "greenhouse": src_greenhouse, "lever": src_lever, "ashby": src_ashby, "smartrecruiters": src_smartrecruiters,
    "remotive": src_remotive, "remoteok": src_remoteok, "himalayas": src_himalayas, "jobicy": src_jobicy,
    "arbeitnow": src_arbeitnow, "internshala": src_internshala, "adzuna": src_adzuna, "jsearch": src_jsearch,
}
ATS_SOURCES = {"Greenhouse", "Lever", "Ashby", "SmartRecruiters"}
