"""Text helpers shared by resume parsing and job matching."""
import html
import re
from collections import Counter
from functools import lru_cache

from .taxonomy import (CITY_ALIASES, COUNTRIES, GENERIC_TITLE_PHRASES, LEVEL_WORDS, LEVELS, REMOTE_WORDS,
                       ROLES, SKILLS, US_STATES, CA_PROVINCES)

_B = r"(?<![a-z0-9+#])"   # left word boundary that also treats + and # as word chars (c++, c#)
_E = r"(?![a-z0-9+#])"


def strip_html(s):
    s = html.unescape(s or "")
    if "&lt;" in s or "&amp;" in s:      # some feeds double-escape
        s = html.unescape(s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=4096)
def _phrase_re(phrase):
    return re.compile(_B + re.escape(phrase) + _E)


def has_phrase(text_lower, phrase):
    return _phrase_re(phrase).search(text_lower) is not None


@lru_cache(maxsize=None)
def _any_re(phrases):
    """One compiled alternation for a tuple of phrases; returns the regex."""
    alts = sorted(set(phrases), key=len, reverse=True)
    return re.compile(_B + "(" + "|".join(re.escape(p) for p in alts) + ")" + _E)


def has_any(text_lower, phrases):
    return bool(phrases) and _any_re(tuple(phrases)).search(text_lower) is not None


# ------------------------------------------------------------------ skills

@lru_cache(maxsize=None)
def _skill_patterns(extra_key=()):
    """Build one big case-insensitive regex and one case-sensitive regex for all skill aliases."""
    skills = dict(SKILLS)
    for name, aliases in extra_key:
        skills.setdefault(name, [])
        skills[name] = list(skills[name]) + list(aliases)
    ci, cs = {}, {}
    for canon, aliases in skills.items():
        sensitive = [a[1:] for a in aliases if a.startswith("=")]
        insensitive = [a.lower() for a in aliases if not a.startswith("=")]
        if not sensitive:                       # ambiguous names never match their bare lowercase form
            insensitive.append(canon.lower())
        for a in insensitive:
            ci.setdefault(a, canon)
        for a in sensitive:
            cs.setdefault(a, canon)

    def build(d, flags):
        if not d:
            return None
        alts = sorted(d, key=len, reverse=True)
        return re.compile(r"(?<![A-Za-z0-9+#])(" + "|".join(re.escape(a) for a in alts) + r")(?![A-Za-z0-9+#])", flags)

    # case-sensitive short names (Go, R, C) must not be followed by '-' or '&' (C-suite, R&D) or "'"
    cs_re = None
    if cs:
        alts = sorted(cs, key=len, reverse=True)
        cs_re = re.compile(r"(?<![A-Za-z0-9+#./-])(" + "|".join(re.escape(a) for a in alts) + r")(?![A-Za-z0-9+#&'’-])")
    return build(ci, re.I), {k.lower(): v for k, v in ci.items()}, cs_re, cs


def find_skills(text, extra_skills=None):
    """Return Counter{canonical_skill: occurrences} for every known skill in text."""
    key = tuple(sorted((k, tuple(v)) for k, v in (extra_skills or {}).items()))
    ci_re, ci_map, cs_re, cs_map = _skill_patterns(key)
    found = Counter()
    if ci_re:
        for m in ci_re.finditer(text):
            found[ci_map[m.group(1).lower()]] += 1
    if cs_re:
        for m in cs_re.finditer(text):
            found[cs_map[m.group(1)]] += 1
    return found


# ------------------------------------------------------------------ titles -> roles

def title_families(title, roles=None):
    """Return (best_families, all_families) a job title belongs to.

    Text in brackets is usually the team ("Engineering Manager (Marketing)"), so it is
    ignored unless nothing else matches. A specific phrase beats a generic one and,
    among specific phrases, the longer one wins; generic phrases all count equally.
    """
    roles = roles or ROLES
    core = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", title)
    for t in (core, title) if core.strip() != title.strip() else (title,):
        t = " " + t.lower() + " "
        hits = []  # (specific, length, role_id)
        for rid, r in roles.items():
            for m in _any_re(tuple(r["titles"])).finditer(t):
                p = m.group(1)
                specific = p not in GENERIC_TITLE_PHRASES
                hits.append((specific, len(p) if specific else 0, rid))
        if hits:
            best = max(h[:2] for h in hits)
            return sorted({h[2] for h in hits if h[:2] == best}), sorted({h[2] for h in hits})
    return [], []


# ------------------------------------------------------------------ seniority

def title_level(title):
    """Seniority implied by a job title: index into LEVELS, or None if the title doesn't say."""
    t = " " + re.sub(r"[(),/|\-–—:]", " ", title.lower()) + " "
    for level in ("intern", "executive", "lead", "senior", "entry"):
        if has_any(t, tuple(LEVEL_WORDS[level])):
            return LEVELS.index(level)
    if re.search(r"\b(?:i|1)\s*$", title.lower().strip()):         # "Software Engineer I"
        return LEVELS.index("entry")
    if re.search(r"\b(?:ii|2)\s*$", title.lower().strip()):        # "Engineer II": mid
        return LEVELS.index("mid")
    return None


_YEARS_RE = re.compile(
    r"(\d{1,2})\s*(?:\+|plus)?\s*(?:(?:-|–|to)\s*\d{1,2}\s*\+?\s*)?(?:years?|yrs?)\.?\s*(?:of\s+)?"
    r"(?:relevant\s+|professional\s+|industry\s+|hands[- ]on\s+|work\s+|working\s+|proven\s+|full[- ]time\s+)?"
    r"(?:experience|exp\b)", re.I)


def required_years(text):
    """Smallest 'N years of experience' requirement mentioned in a job description, or None."""
    nums = [int(m.group(1)) for m in _YEARS_RE.finditer(text[:8000])]
    nums = [n for n in nums if n < 30]
    return min(nums) if nums else None


# ------------------------------------------------------------------ places

def city_variants(city):
    c = city.lower().strip()
    return {c, *CITY_ALIASES.get(c, [])}


def find_country(text, header_only_text=None):
    """Best-guess ISO2 country code from free text (cities, country names, US state codes)."""
    t = " " + text.lower() + " "
    for code, c in COUNTRIES.items():
        for city in c["cities"]:
            if len(city) > 3 and has_phrase(t, city):
                return code, city
    for code, c in COUNTRIES.items():
        for a in c["aliases"]:
            if len(a) > 3 and has_phrase(t, a):
                return code, None
    states = re.search(r",\s*(" + "|".join(US_STATES) + r")\b(?:\s+\d{5})?", text)
    if states:
        return "us", None
    if re.search(r",\s*(" + "|".join(CA_PROVINCES) + r")\b", text):
        return "ca", None
    return None, None


def _country_words(code, min_len=1):
    c = COUNTRIES.get(code) or {}
    return tuple(w for w in list(c.get("aliases", [])) + list(c.get("cities", [])) if len(w) >= min_len)


def location_mentions_country(loc_lower, code):
    if code not in COUNTRIES:
        return False
    if has_any(loc_lower, _country_words(code)):
        return True
    up = loc_lower.upper()
    if code == "us" and re.search(r"(?:^|,\s*)(" + "|".join(US_STATES) + r")\b", up):
        return True
    if code == "ca" and re.search(r"(?:^|,\s*)(" + "|".join(CA_PROVINCES) + r")\b", up):
        return True
    return False


def is_remote_text(loc_lower):
    return has_any(loc_lower, tuple(REMOTE_WORDS))


_NOISE = tuple(REMOTE_WORDS + ["only", "based", "friendly", "first", "hybrid", "or", "and", "in", "from", "within",
                               "time zone", "timezone", "timezones", "time zones", "hours", "overlap", "utc", "gmt",
                               "cet", "cest", "est", "pst", "et", "pt", "ist", "bst", "plus", "minus", "any",
                               "location", "locations", "flexible", "multiple", "various", "office", "the", "of", "to"])
def remote_restriction_ok(loc_lower, code):
    """For a remote job: can a candidate living in `code` take it?

    Unrestricted ("Remote", "Worldwide", "Anywhere", timezone notes) -> yes.
    Otherwise the location has to name the candidate's country or one of its regions.
    """
    rest = re.sub(r"[^a-z0-9äöüéèáíóúñçå]+", " ", loc_lower)
    rest = _any_re(_NOISE).sub(" ", rest)
    rest = re.sub(r"\b[+-]?\d+\b", " ", rest).strip()
    if not rest:
        return True
    if location_mentions_country(rest, code):
        return True
    region = COUNTRIES.get(code, {}).get("region", [])
    return has_any(rest, tuple(region))
