"""Read a resume (txt / md / pdf / docx) and turn it into a search profile."""
import math
import re
import shutil
import subprocess
import zipfile
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

from .taxonomy import COUNTRIES, LEVELS, ROLES, SKILLS, WEAK_SKILLS
from .textutil import find_country, find_skills, has_phrase, title_level


# ------------------------------------------------------------------ loading

def load_resume(path):
    """Return the plain text of a resume file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Resume not found: {path}")
    ext = path.suffix.lower()
    if ext == ".pdf":
        return _read_pdf(path)
    if ext == ".docx":
        return _read_docx(path)
    if ext in (".doc", ".odt", ".rtf", ".pages"):
        raise ValueError(f"{ext} files aren't supported. Save your resume as PDF, DOCX or TXT.")
    return path.read_text(encoding="utf-8-sig", errors="replace")


def _read_pdf(path):
    try:
        from pypdf import PdfReader
        text = "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
        if text.strip():
            return text
    except ImportError:
        pass
    if shutil.which("pdftotext"):
        out = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True,
                             encoding="utf-8", errors="replace")
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout
    raise RuntimeError("Can't read PDF: run `pip install pypdf` (or install poppler's pdftotext), "
                       "or save the resume as .txt / .docx. Scanned image-only PDFs need OCR first.")


def _read_docx(path):
    """Minimal .docx reader using only the standard library."""
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", errors="replace")
    xml = re.sub(r"<w:tab/>", "\t", xml)
    xml = re.sub(r"<w:br/>|</w:p>", "\n", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    import html
    return html.unescape(text)


# ------------------------------------------------------------------ sections

SECTION_WORDS = {
    "experience": ["experience", "work experience", "professional experience", "employment", "employment history",
                   "work history", "career history", "relevant experience", "internships", "internship",
                   "professional background", "industry experience", "clinical experience", "teaching experience"],
    "education": ["education", "academic background", "academics", "qualifications", "academic qualifications",
                  "education and training", "educational background"],
    "skills": ["skills", "technical skills", "core skills", "key skills", "skills & tools", "skills and tools",
               "tools", "technologies", "tech stack", "core competencies", "competencies", "expertise",
               "areas of expertise", "skills & expertise", "tools & technologies", "software"],
    "projects": ["projects", "personal projects", "academic projects", "key projects", "selected projects", "portfolio"],
    "summary": ["summary", "professional summary", "profile", "about me", "objective", "career objective", "about"],
    "other": ["certifications", "certificates", "licenses", "achievements", "awards", "honors", "publications",
              "volunteer", "volunteering", "positions of responsibility", "leadership", "extracurricular",
              "activities", "languages", "interests", "hobbies", "references", "coursework", "courses", "training"],
}
_HEADING = {w: kind for kind, words in SECTION_WORDS.items() for w in words}


def split_sections(text):
    """Return {kind: text} using common resume headings; unknown text goes to 'header'."""
    sections = {"header": []}
    current = "header"
    for line in text.splitlines():
        key = re.sub(r"[^a-z& ]", "", line.lower()).strip()
        key = re.sub(r"\s+", " ", key)
        if key in _HEADING and len(line.strip()) < 45:
            current = _HEADING[key]
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return {k: "\n".join(v) for k, v in sections.items()}


# ------------------------------------------------------------------ experience

MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
_MONTH = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?"
_POINT = rf"(?:{_MONTH}\s*'?\d{{2,4}}|\d{{1,2}}\s*[/.-]\s*\d{{4}}|\d{{4}})"
_RANGE_RE = re.compile(rf"({_POINT})\s*(?:-|–|—|to|until|till)\s*({_POINT}|present|current|now|today|ongoing|date)", re.I)


def _to_month(s, today):
    s = s.lower().strip()
    if s in ("present", "current", "now", "today", "ongoing", "date"):
        return today.year * 12 + today.month
    m = re.match(rf"({_MONTH})\s*'?(\d{{2,4}})", s)
    if m:
        y = int(m.group(2))
        y = y + 2000 if y < 100 else y
        return y * 12 + MONTHS[m.group(1)[:3]]
    m = re.match(r"(\d{1,2})\s*[/.-]\s*(\d{4})", s)
    if m:
        return int(m.group(2)) * 12 + max(1, min(12, int(m.group(1))))
    m = re.match(r"(\d{4})", s)
    if m:
        return int(m.group(1)) * 12 + 1
    return None


def date_ranges(text, today=None):
    """Yield (start_month_index, end_month_index, line) for every date range in text."""
    today = today or date.today()
    for line in text.splitlines():
        for m in _RANGE_RE.finditer(line):
            a, b = _to_month(m.group(1), today), _to_month(m.group(2), today)
            now = today.year * 12 + today.month
            if re.fullmatch(r"\d{4}", m.group(2).strip()) and b:
                b += 11                  # a bare end year ("2019 - 2021") means "through 2021"
            if a and b and 1950 * 12 < a <= b and a <= now:
                yield a, min(b, now), line


def years_of_experience(sections, full_text, today=None):
    exp = sections.get("experience", "")
    source = exp
    if not source.strip():
        # No experience heading: use every range that isn't in education
        edu = sections.get("education", "")
        source = "\n".join(l for l in full_text.splitlines() if l not in edu.splitlines())
    spans = []
    for a, b, line in date_ranges(source, today):
        weight = 0.5 if re.search(r"\b(intern|internship|trainee|research assistant|fellowship|volunteer)\b",
                                  line, re.I) else 1.0
        spans.append((a, b + 1, weight))
    # merge overlaps (keep the larger weight where they overlap)
    months = {}
    for a, b, w in spans:
        for m in range(a, b):
            months[m] = max(months.get(m, 0), w)
    years = sum(months.values()) / 12
    stated = [int(n) for n in re.findall(r"(\d{1,2})\+?\s*(?:years|yrs)\s+(?:of\s+)?(?:professional\s+|industry\s+|"
                                         r"work\s+|hands-on\s+)?experience", full_text[:3000], re.I)]
    if stated:
        years = max(years, max(n for n in stated if n < 45))
    return round(years, 1)


def is_student(sections, full_text, years, today=None):
    today = today or date.today()
    edu = sections.get("education", "") or full_text
    if years >= 3:
        return False
    if re.search(r"\b(expected|anticipated|graduating|class of|currently pursuing|pursuing)\b", edu, re.I):
        for y in re.findall(r"(20\d\d)", edu):
            if int(y) >= today.year:
                return True
        if re.search(r"currently pursuing|pursuing", edu, re.I):
            return True
    for a, b, line in date_ranges(edu, today):
        if re.search(r"present|current|now|ongoing", line, re.I) or b // 12 > today.year:
            return True
    # "2024 – 2028" with a future end year
    for m in re.finditer(r"(20\d\d)\s*(?:-|–|—|to)\s*(20\d\d)", edu):
        if int(m.group(2)) > today.year or (int(m.group(2)) == today.year and today.month < 7):
            return True
    return False


# ------------------------------------------------------------------ profile

@dataclass
class Profile:
    name: str = ""
    skills: dict = field(default_factory=dict)    # canonical skill -> weight (1..3)
    roles: list = field(default_factory=list)     # role ids, best first
    role_scores: dict = field(default_factory=dict)
    level: str = "entry"                          # one of LEVELS except intern; "student" maps to intern+entry
    student: bool = False
    years: float = 0.0
    country: str = ""                             # ISO2, lowercase
    cities: list = field(default_factory=list)
    remote: bool = True
    custom_titles: list = field(default_factory=list)  # free-text target titles from config
    text: str = ""

    @property
    def level_index(self):
        return LEVELS.index(self.level)

    @property
    def country_name(self):
        return COUNTRIES.get(self.country, {}).get("name", self.country.upper() or "anywhere")

    def wanted_levels(self):
        """Job levels this candidate should see -> points multiplier (1 = perfect fit)."""
        i = self.level_index
        if self.student:
            return {0: 1.0, 1: 0.85}
        want = {i: 1.0}
        if i - 1 >= 1:
            want[i - 1] = 0.6
        if i + 1 < len(LEVELS):
            want[i + 1] = 0.6
        if i == 1:
            want[0] = 0.5        # recent grads can still use internships / graduate schemes
        return want

    def summary(self):
        lvl = "student (internships + entry-level)" if self.student else f"{self.level} (~{self.years:g} yrs)"
        where = ", ".join(c.title() for c in self.cities) or "anywhere"
        roles = ", ".join(ROLES[r]["name"] if r in ROLES else r for r in self.roles) or "(none detected)"
        top = sorted(self.skills, key=lambda s: -self.skills[s])[:15]
        return (f"Name:      {self.name or '(not found)'}\n"
                f"Roles:     {roles}\n"
                f"Level:     {lvl}\n"
                f"Location:  {where} · {self.country_name}" + (" · remote OK" if self.remote else "") + "\n"
                f"Skills:    {', '.join(top)}" + (f" (+{len(self.skills) - 15} more)" if len(self.skills) > 15 else ""))

    def to_dict(self):
        d = asdict(self)
        d.pop("text")
        return d


def _guess_name(text):
    for line in text.splitlines()[:6]:
        s = re.sub(r"^[#*\s]+|[*\s]+$", "", line)          # markdown "# Name" / "**Name**"
        s = re.split(r"\s*[,|·•]\s*", s)[0].strip()          # "Dana Okafor, RN, BSN"
        key = re.sub(r"[^a-z& ]", "", s.lower()).strip()
        if key in _HEADING:
            continue
        if 2 <= len(s.split()) <= 4 and len(s) < 40 and re.fullmatch(r"[^\W\d_][^\W\d_ .'\-]*(?:[ .'\-]+[^\W\d_]+)+\.?", s) \
                and not any(w in s.lower() for w in ("resume", "curriculum", "vitae", "engineer", "designer",
                                                       "developer", "manager", "specialist", "analyst")):
            return s.title() if s.isupper() else s
    return ""


def _recent_title_level(exp_text):
    """Level implied by the first job title in the experience section (resumes are newest-first)."""
    for line in exp_text.splitlines()[:25]:
        s = line.strip()
        if not s or s[0] in "•-*–·" or len(s) > 110:
            continue
        lvl = title_level(s)
        if lvl is not None:
            return lvl
    return None


def build_profile(text, overrides=None, today=None):
    """Extract a search profile from resume text. `overrides` comes from config.json."""
    o = overrides or {}
    today = today or date.today()
    sections = split_sections(text)
    p = Profile(text=text, name=o.get("name") or _guess_name(text))

    # ---- skills: count mentions, boost those listed in a skills section or used in experience
    extra = o.get("extra_skill_aliases") or {}
    counts = find_skills(text, extra)
    in_skills = find_skills(sections.get("skills", ""), extra)
    in_work = find_skills(sections.get("experience", "") + "\n" + sections.get("projects", ""), extra)
    weights = {}
    for s, n in counts.items():
        w = 1.0 + 0.5 * min(n - 1, 3) + (0.5 if s in in_skills else 0) + (0.5 if s in in_work else 0)
        if s in WEAK_SKILLS:
            w *= 0.5
        weights[s] = round(min(3.0, w), 2)
    for s in o.get("extra_skills", []):
        weights[s.lower()] = 3.0
    for s in o.get("ignore_skills", []):
        weights.pop(s.lower(), None)
    p.skills = dict(sorted(weights.items(), key=lambda kv: -kv[1]))

    # ---- experience / level
    p.years = years_of_experience(sections, text, today)
    p.student = is_student(sections, text, p.years, today)
    if p.years < 2:
        lvl = 1
    elif p.years < 6:
        lvl = 2
    elif p.years < 11:
        lvl = 3
    else:
        lvl = 4
    # the most recent job title, when it states a level, beats a count of years
    t_lvl = _recent_title_level(sections.get("experience", ""))
    if t_lvl is not None and not p.student and t_lvl >= 1 and not (t_lvl == 1 and p.years >= 4):
        lvl = t_lvl
    p.level = LEVELS[max(1, lvl)]
    forced = (o.get("level") or "auto").lower()
    if forced in ("student", "intern", "internship"):
        p.student, p.level = True, "entry"
    elif forced in LEVELS:
        p.student, p.level = False, forced

    # ---- roles: skill overlap with each family + titles the person already held
    title_text = " ".join(l for l in (sections.get("header", "") + "\n" + sections.get("experience", "") + "\n" +
                                      sections.get("summary", "")).splitlines()
                          if l.strip() and l.strip()[0] not in "•-*–·").lower()
    scores = {}
    for rid, r in ROLES.items():
        rs = [p.skills.get(s, 0) for s in r["skills"]]
        skill_part = sum(sorted(rs, reverse=True)[:8])  # top-8 so big families don't win by size alone
        title_part = 4.0 if any(has_phrase(title_text, t) for t in r["titles"] if len(t) > 3 and t not in
                                ("software engineer", "software developer", "developer", "engineer")) else 0
        scores[rid] = round(skill_part + title_part, 2)
    ranked = sorted(scores, key=lambda r: -scores[r])
    top = scores[ranked[0]] if ranked else 0
    p.roles = [r for r in ranked[:4] if scores[r] >= max(3.0, 0.6 * top)][:3]
    p.role_scores = {r: scores[r] for r in ranked[:6]}
    if o.get("roles"):
        wanted, custom = [], []
        for r in o["roles"]:
            rid = _resolve_role(r)
            (wanted if rid else custom).append(rid or r)
        p.roles = list(dict.fromkeys(wanted + ([] if o.get("roles_exclusive") else p.roles)))[:5]
        p.custom_titles = custom

    # ---- location
    header = sections.get("header", "")[:600]
    code, city = find_country(header)
    if not code:
        for c, info in COUNTRIES.items():
            if info["phone"] != "+1" and re.search(re.escape(info["phone"]) + r"[\s\-(]*\d", header):
                code = c
                break
        else:
            if re.search(r"\+1[\s\-(]*\d{3}", header):
                code = "us"
    p.country = (o.get("country") or code or "").lower()
    if p.country and len(p.country) > 2:   # allow "India" / "United Kingdom" in config
        p.country = next((c for c, i in COUNTRIES.items() if p.country in i["aliases"] or
                          p.country == i["name"].lower()), p.country[:2])
    p.cities = [c.lower() for c in (o.get("locations") or ([city] if city else []))]
    p.remote = o.get("remote", True) not in (False, "no", "false")
    return p


def _resolve_role(name):
    n = name.lower().strip()
    for rid, r in ROLES.items():
        if n == rid or n == r["name"].lower() or n in r["titles"] or n in r["queries"]:
            return rid
    for rid, r in ROLES.items():
        if any(has_phrase(" " + n + " ", t) for t in r["titles"] if t not in ("software engineer",)):
            return rid
    return None
