"""Decide whether a job fits a profile, and score it 0-100 with a short explanation.

Score = title fit (30) + skill overlap (35) + seniority fit (15) + location (15) + small bonuses.
Jobs that are the wrong field, wrong level or in an unreachable location are dropped (None).
"""
import re
from datetime import datetime, timedelta, timezone

from .sources import ATS_SOURCES
from .taxonomy import CONVERSION_PHRASES, ENTRY_DESC_PHRASES, LEVELS, ROLES, WEAK_SKILLS
from .textutil import (city_variants, find_skills, has_phrase, is_remote_text, location_mentions_country,
                       remote_restriction_ok, required_years, title_families, title_level)

UNSPECIFIED_FIT = {"entry": 0.75, "mid": 0.9, "senior": 0.75, "lead": 0.55, "executive": 0.4}
KIND = {0: "Internship", 1: "Entry-level", 2: "Mid-level", 3: "Senior", 4: "Lead / Staff", 5: "Executive"}


def to_date(v):
    """ISO strings, epoch seconds or epoch ms -> aware datetime (or None)."""
    if v in (None, ""):
        return None
    try:
        if isinstance(v, (int, float)) or (isinstance(v, str) and v.isdigit()):
            v = float(v)
            return datetime.fromtimestamp(v / 1000 if v > 1e11 else v, tz=timezone.utc)
        d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def job_level(j):
    lvl = title_level(j["title"])
    if lvl is not None:
        return lvl
    jt = j["job_type"].lower()
    if j["source"] == "Internshala" or "intern" in jt:
        return 0
    head = j["description"][:1500].lower()
    if any(p in head for p in ENTRY_DESC_PHRASES):
        return 1
    return None


def location_points(j, profile, cfg):
    """Points for location fit, or None if the candidate can't take this job."""
    loc = j["location"].lower()
    if any(has_phrase(loc, v) for c in profile.cities for v in city_variants(c)):
        return 15, "in " + profile.cities[0].title() if len(profile.cities) == 1 else "preferred city"
    remote = j["remote"] or is_remote_text(loc) or not loc.strip()
    if remote and profile.remote and (not profile.country or remote_restriction_ok(loc, profile.country)):
        bare = not re.sub(r"[^a-z]", "", re.sub(r"remote|anywhere|worldwide|global|work from home", "", loc))
        if j["source"] in ATS_SOURCES and bare and profile.country not in ("us", "ca"):
            return 6, "remote (region unclear)"   # company boards often mean "remote, US only"
        return 12, "remote"
    # remote-but-restricted-elsewhere falls through: it only fits if it names the candidate's country
    if profile.country and location_mentions_country(loc, profile.country):
        if cfg.get("anywhere_in_country", True) or not profile.cities:
            return 8, f"in {profile.country_name}"
        return None, ""
    if not profile.country:
        return 8, ""
    if cfg.get("relocate"):
        return 3, "relocation"
    return None, ""


def evaluate(j, profile, cfg):
    """Return a match dict, or None if the job should be dropped."""
    title = j["title"]
    tl = " " + title.lower() + " "
    if any(w.lower() in tl for w in cfg.get("exclude_title_words", [])):
        return None
    if any(w.lower() in (j["company"] or "").lower() for w in cfg.get("exclude_companies", [])):
        return None

    # ---- seniority
    lvl = job_level(j)
    want = profile.wanted_levels()
    if lvl is None:
        if profile.student:
            return None
        level_fit = UNSPECIFIED_FIT[profile.level]
    else:
        level_fit = want.get(lvl)
        if not level_fit:
            return None
    desc = j["description"]
    ry = required_years(desc)
    if ry is not None and (lvl is None or lvl >= 1):
        gap = ry - profile.years
        if (profile.student and ry >= 2) or gap > 3:
            return None
        if gap > 1:
            level_fit *= 0.7

    # ---- location
    loc_pts, loc_why = location_points(j, profile, cfg)
    if loc_pts is None:
        return None

    # ---- title / role family
    best, allf = title_families(title)
    cand = profile.roles
    groups = {ROLES[r]["group"] for r in cand if r in ROLES}
    custom_hit = any(has_phrase(tl, t.lower()) for t in profile.custom_titles)
    if custom_hit or (best and best[0] in cand[:1]) or (cand and cand[0] in best):
        title_frac, title_why = 1.0, ROLES[cand[0]]["name"] if cand and not custom_hit else "target title"
    elif any(b in cand for b in best):
        r = next(b for b in best if b in cand)
        title_frac, title_why = 0.9, ROLES[r]["name"]
    elif any(a in cand for a in allf):
        r = next(a for a in allf if a in cand)
        title_frac, title_why = 0.7, ROLES[r]["name"] + " (partial)"
    elif best and groups & {ROLES[b]["group"] for b in best}:
        title_frac, title_why = 0.35, "related role"
    elif best:
        return None                              # clearly a different field
    else:
        title_frac, title_why = 0.0, ""

    # ---- skills
    text = (title + " " + title + " " + desc[:6000])
    job_sk = find_skills(text)
    matched = [s for s in job_sk if s in profile.skills]
    mw = sum(profile.skills[s] for s in matched)
    strong_job = [s for s in job_sk if s not in WEAK_SKILLS]
    strong_hit = [s for s in strong_job if s in profile.skills]
    cover = len(strong_hit) / max(3, len(strong_job))
    skill_frac = 0.65 * min(1.0, mw / 9) + 0.35 * min(1.0, cover)
    thin = len(desc) < 200
    if thin and title_frac >= 0.7:
        skill_frac = max(skill_frac, 0.4)       # no description to judge; trust the title a little
    if title_frac == 0 and (skill_frac < 0.5 or len(strong_hit) < 3):
        return None
    if not thin and not matched:
        return None                              # a real description that shares nothing with the resume
    if title_frac <= 0.35 and skill_frac < 0.35:
        return None

    # ---- bonuses / penalties
    score = 30 * title_frac + 35 * skill_frac + 15 * level_fit + loc_pts
    low = (title + " " + desc[:4000]).lower()
    conv = bool(j.get("ppo_hint")) or (lvl == 0 and any(p in low for p in CONVERSION_PHRASES))
    if conv:
        score += 5
    if "unpaid" in (j.get("stipend") or "").lower() or "unpaid" in title.lower():
        score -= 10
    posted = to_date(j.get("posted"))
    if posted and posted < datetime.now(timezone.utc) - timedelta(days=cfg.get("max_age_days", 30)):
        score -= 15
    score = int(round(max(0, min(100, score))))

    top_sk = sorted(matched, key=lambda s: (-profile.skills[s], s))
    why = [w for w in (title_why, f"{len(matched)} matching skills" if matched else "", loc_why,
                       f"asks {ry}+ yrs" if ry else "") if w]
    return {
        "score": score, "level": lvl, "kind": KIND.get(lvl, "Level not stated"), "conversion": conv,
        "matched_skills": ", ".join(top_sk[:8]), "why": " · ".join(why),
        "posted": posted.strftime("%Y-%m-%d") if posted else "",
    }
