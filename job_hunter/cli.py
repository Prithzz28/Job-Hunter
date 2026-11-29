"""Command line entry point: job-hunter RESUME [options]"""
import argparse
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from . import __version__, sources
from .config import load_config, load_env
from .matching import evaluate
from .output import load_tracker, save_tracker, sort_rows, write_json, write_report
from .resume import build_profile, load_resume
from .sources import SOURCES, fill_descriptions, log

EPILOG = """examples:
  job-hunter resume.pdf                          detect everything from the resume
  job-hunter resume.pdf --profile                just show what was detected
  job-hunter cv.docx --location Berlin --remote  override location
  job-hunter cv.txt --roles "Data Analyst,Product Analyst" --level entry
  job-hunter cv.pdf --sources greenhouse,lever,remotive --min-score 65
"""


def parse_args(argv=None):
    ap = argparse.ArgumentParser(prog="job-hunter", description="Find jobs that fit your resume.",
                                 epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("resume", nargs="?", help="resume file: .pdf, .docx, .txt or .md")
    ap.add_argument("-c", "--config", help="config file (default: ./config.json if present)")
    ap.add_argument("-o", "--out", help="output folder (default: results/<resume name>)")
    ap.add_argument("--roles", help="comma-separated target job titles (default: detected from resume)")
    ap.add_argument("--level", choices=["auto", "student", "entry", "mid", "senior", "lead", "executive"])
    ap.add_argument("--location", help="comma-separated preferred cities")
    ap.add_argument("--country", help="country name or ISO code (default: detected)")
    ap.add_argument("--remote", dest="remote", action="store_true", default=None, help="include remote jobs (default)")
    ap.add_argument("--no-remote", dest="remote", action="store_false", help="on-site/hybrid jobs only")
    ap.add_argument("--relocate", action="store_true", default=None, help="include jobs in other countries")
    ap.add_argument("--min-score", type=int)
    ap.add_argument("--sources", help="comma-separated: " + ",".join(SOURCES))
    ap.add_argument("--profile", action="store_true", help="print the detected profile and exit")
    ap.add_argument("--all", action="store_true", help="show every match, not only ones new since last run")
    ap.add_argument("-v", "--verbose", action="store_true", help="show per-source errors")
    ap.add_argument("--version", action="version", version=f"job-hunter {__version__}")
    return ap.parse_args(argv)


def apply_cli_overrides(cfg, a):
    if a.roles:
        cfg["roles"] = [r.strip() for r in a.roles.split(",") if r.strip()]
    if a.level:
        cfg["level"] = a.level
    if a.location:
        cfg["locations"] = [c.strip() for c in a.location.split(",") if c.strip()]
    if a.country:
        cfg["country"] = a.country
    if a.remote is not None:
        cfg["remote"] = a.remote
    if a.relocate:
        cfg["relocate"] = True
    if a.min_score is not None:
        cfg["min_score"] = a.min_score
    if a.sources:
        cfg["sources"] = [s.strip() for s in a.sources.split(",")]
    return cfg


def collect(profile, cfg, names):
    """Run sources in parallel; return (jobs, per-source counts)."""
    def run(n):
        t = time.time()
        try:
            got = SOURCES[n](profile, cfg)
        except Exception as e:                      # one broken source must not kill the run
            log(f"  {n}: failed ({e})")
            got = []
        return n, got, time.time() - t

    raw, counts = [], {}
    with ThreadPoolExecutor(6) as ex:
        for n, got, secs in ex.map(run, names):
            counts[n] = len(got)
            log(f"  {n:16} {len(got):5} jobs  ({secs:.0f}s)")
            raw += got
    return raw, counts


def dedupe(jobs):
    seen_url, seen_key, out = set(), set(), []
    for j in jobs:
        if not j["url"] or not j["title"]:
            continue
        key = (re.sub(r"\W+", "", j["title"].lower()), re.sub(r"\W+", "", j["company"].lower()),
               re.sub(r"\W+", "", j["location"].lower())[:20])
        if j["url"] in seen_url or key in seen_key:
            continue
        seen_url.add(j["url"])
        seen_key.add(key)
        out.append(j)
    return out


def rank(jobs, profile, cfg):
    """Evaluate jobs, fetching missing descriptions for the ones that pass the first cut."""
    first = [(j, evaluate(j, profile, cfg)) for j in jobs]
    # skill points (max 35) are what a description can add, so skip jobs that could never reach min_score
    need_detail = [j for j, m in first if m and j.get("_detail") and len(j["description"]) < 200
                   and m["score"] + 22 >= cfg["min_score"]]
    if need_detail:
        fill_descriptions(need_detail)
    refetched = {id(j) for j in need_detail}
    matches = []
    for j, m in first:
        if m and id(j) in refetched:
            m = evaluate(j, profile, cfg)
        j.pop("_detail", None)
        if m and m["score"] >= cfg["min_score"]:
            j.update(m)
            matches.append(j)
    matches.sort(key=lambda j: -j["score"])
    return matches


def output_dir(cfg, a, resume_path):
    if a.out:
        return Path(a.out)
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", Path(resume_path).stem)
    d = cfg.get("output_dir") or "results/{resume}"
    base = Path(cfg["_config_path"]).parent if cfg.get("_config_path") and not Path(d).is_absolute() else Path.cwd()
    return (base / d.replace("{resume}", stem)).resolve()


def to_row(j, today):
    conv = "yes" if j.get("conversion") else ""
    return {"status": "To review", "score": j["score"], "title": j["title"],
            "company": j["company"], "location": j["location"], "kind": j["kind"], "conversion": conv,
            "stipend": j.get("stipend", ""), "matched_skills": j["matched_skills"], "why": j["why"],
            "source": j["source"], "url": j["url"], "posted": j.get("posted", ""), "first_seen": today, "notes": ""}


def _safe_console():
    """Windows consoles often use cp1252/cp437; never crash on a job title with emoji or non-Latin text."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _safe_console()
    a = parse_args(argv)
    sources.VERBOSE = a.verbose
    cfg = apply_cli_overrides(load_config(a.config), a)
    load_env(Path.cwd(), Path(cfg["_config_path"]).parent if cfg.get("_config_path") else Path.cwd())

    resume_path = a.resume or cfg.get("resume") or cfg.get("resume_file")
    if not resume_path:
        print("Give me a resume:  job-hunter path/to/resume.pdf   (or set \"resume\" in config.json)", file=sys.stderr)
        return 2
    if not a.resume and cfg.get("_config_path"):
        resume_path = Path(cfg["_config_path"]).parent / resume_path
    try:
        text = load_resume(resume_path)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if len(text.strip()) < 100:
        print("error: couldn't read much text from the resume (is it a scanned image?)", file=sys.stderr)
        return 2

    profile = build_profile(text, cfg)
    log("\n" + profile.summary() + "\n")
    if a.profile:
        print(json.dumps(profile.to_dict(), indent=2))
        return 0
    if not profile.roles and not profile.custom_titles:
        print("Couldn't tell which roles fit this resume. Pass --roles \"Job Title, Other Title\".", file=sys.stderr)
        return 2
    if not profile.country:
        log("Note: no location found on the resume. Pass --location / --country for better results.\n")

    names = cfg.get("sources") or list(SOURCES)
    unknown = [n for n in names if n not in SOURCES]
    if unknown:
        print(f"error: unknown source(s) {unknown}; choose from {', '.join(SOURCES)}", file=sys.stderr)
        return 2
    log("Searching...")
    raw, counts = collect(profile, cfg, names)
    jobs = dedupe(raw)
    matches = rank(jobs, profile, cfg)
    log(f"\n{len(raw)} collected -> {len(jobs)} unique -> {len(matches)} matches scoring {cfg['min_score']}+")

    out = output_dir(cfg, a, resume_path)
    out.mkdir(parents=True, exist_ok=True)
    tracker_path = out / "jobs_tracker.csv"
    tracker = load_tracker(tracker_path)
    new = matches if a.all else [j for j in matches if j["url"] not in tracker]
    log(f"{len([j for j in matches if j['url'] not in tracker])} are new since the last run")

    today = datetime.now().strftime("%Y-%m-%d")
    new_rows = []
    for j in new:
        r = to_row(j, today)
        if j["url"] in tracker:                        # --all: refresh scores, keep user's columns
            old = tracker[j["url"]]
            r.update({k: old.get(k, "") for k in ("status", "notes", "first_seen")})
        tracker[j["url"]] = r
        new_rows.append(r)

    rows = sort_rows(tracker.values())
    save_tracker(tracker_path, rows)
    stats = {"collected": len(raw), "sources": sum(1 for v in counts.values() if v)}
    write_report(out / "report.html", profile, new_rows[: cfg.get("report_limit", 150)], len(rows), stats)
    write_json(out / "matches.json", profile, new_rows)
    log(f"\nSaved:  {out / 'report.html'}\n        {tracker_path}")
    for r in new_rows[:15]:
        log(f"  {str(r['score']):>3}  {r['title'][:46]:46}  {r['company'][:20]:20}  {r['location'][:24]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
