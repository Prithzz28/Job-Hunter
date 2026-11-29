"""CSV tracker (keeps your status/notes between runs) and the HTML report."""
import csv
import html
import json
from datetime import datetime

from .taxonomy import ROLES

FIELDS = ["status", "score", "title", "company", "location", "kind", "conversion", "stipend",
          "matched_skills", "why", "source", "url", "posted", "first_seen", "notes"]

_DATE_FORMATS = ("%Y-%m-%d", "%m-%d-%y", "%d-%m-%Y", "%m/%d/%Y", "%d/%m/%Y", "%m/%d/%y", "%Y/%m/%d", "%d.%m.%Y")


def norm_date(s):
    """Spreadsheets love to rewrite dates (2026-11-23 -> 11-23-26). Normalise back to ISO."""
    s = (s or "").strip()
    for f in _DATE_FORMATS:
        try:
            return datetime.strptime(s, f).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return s


def load_tracker(path):
    if not path.exists():
        return {}
    # utf-8-sig: Excel/LibreOffice add a BOM, which would otherwise rename the first column
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = {}
        for r in csv.DictReader(f):
            r = {(k or "").strip(): v for k, v in r.items()}
            if r.get("url"):
                r["first_seen"] = norm_date(r.get("first_seen"))
                rows[r["url"]] = r
        return rows


def save_tracker(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore", restval="")
        w.writeheader()
        w.writerows(rows)


def _int(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def sort_rows(rows):
    return sorted(rows, key=lambda r: (r.get("first_seen", ""), _int(r.get("score"))),
                  reverse=True)


def write_json(path, profile, rows):
    path.write_text(json.dumps({"generated": datetime.now().isoformat(timespec="seconds"),
                                "profile": profile.to_dict(), "matches": rows}, indent=2, ensure_ascii=False),
                    encoding="utf-8")


def write_report(path, profile, new_rows, total_in_tracker, stats):
    def badge(score):
        s = _int(score)
        cls = "hi" if s >= 80 else "mid" if s >= 65 else "lo"
        return f"<div class='score {cls}'>{s}</div>"

    def row(r):
        conv = "<span class=tag>conversion ✓</span>" if r.get("conversion") == "yes" else ""
        stipend = f"<span class=tag>{html.escape(r['stipend'])}</span>" if r.get("stipend") else ""
        reason = r.get("why", "")
        skills = "".join(f"<span class=sk>{html.escape(s)}</span>" for s in r.get("matched_skills", "").split(", ") if s)
        search = html.escape(" ".join(str(r.get(k, "")) for k in ("title", "company", "location", "matched_skills",
                                                                  "source", "kind")).lower())
        attrs = (f"data-kind='{html.escape(r['kind'])}' data-q='{search}' data-score='{_int(r['score'])}' "
                 f"data-posted='{html.escape(r.get('posted') or '')}' "
                 f"data-company='{html.escape((r.get('company') or '').lower())}' "
                 f"data-title='{html.escape((r.get('title') or '').lower())}'")
        return (f"<article {attrs}>"
                f"{badge(r['score'])}<div class=body>"
                f"<a class=title href='{html.escape(r['url'])}' target=_blank rel=noopener>{html.escape(r['title'])}</a>"
                f"<div class=meta>{html.escape(r['company'])} · {html.escape(r['location'] or '—')} · "
                f"{html.escape(r['kind'])} · {html.escape(r['source'])}"
                f"{' · ' + html.escape(r['posted']) if r.get('posted') else ''}</div>"
                f"<div class=why>{html.escape(reason)} {conv}{stipend}</div><div class=skills>{skills}</div>"
                f"</div></article>")

    kinds = sorted({r["kind"] for r in new_rows})
    chips = "".join(f"<button data-k='{html.escape(k)}'>{html.escape(k)}</button>" for k in kinds)
    body = "\n".join(row(r) for r in new_rows) or "<p class=empty>No new matches this run. Check back tomorrow, " \
                                                  "or lower <code>min_score</code> in config.json.</p>"
    roles = ", ".join(ROLES[r]["name"] if r in ROLES else r for r in profile.roles + profile.custom_titles)
    level = "Student · internships & entry-level" if profile.student else f"{profile.level.title()} · ~{profile.years:g} yrs"
    where = ", ".join(c.title() for c in profile.cities) or profile.country_name
    path.write_text(f"""<!doctype html>
<html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Job matches · {html.escape(profile.name or 'resume')} · {datetime.now():%d %b %Y}</title>
<style>
:root{{--bg:#fafaf9;--fg:#1c1917;--mut:#78716c;--card:#fff;--line:#e7e5e4;--acc:#2563eb;--hi:#15803d;--mid:#b45309;--lo:#78716c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0c0a09;--fg:#f5f5f4;--mut:#a8a29e;--card:#1c1917;--line:#292524;--acc:#60a5fa;--hi:#4ade80;--mid:#fbbf24;--lo:#a8a29e}}}}
*{{box-sizing:border-box}}body{{font:15px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg);max-width:980px;margin:0 auto;padding:2rem 1rem}}
h1{{font-size:1.6rem;margin:0 0 .25rem}}.sub{{color:var(--mut);margin:0 0 1.25rem}}
.profile{{display:grid;grid-template-columns:max-content 1fr;gap:.2rem 1rem;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:1rem 1.25rem;margin-bottom:1rem;font-size:14px}}
.profile b{{color:var(--mut);font-weight:500}}
.bar{{display:flex;gap:.5rem;flex-wrap:wrap;margin:1rem 0;position:sticky;top:0;background:var(--bg);padding:.5rem 0}}
input{{flex:1;min-width:200px;padding:.55rem .8rem;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);font:inherit}}
button{{padding:.45rem .8rem;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--fg);cursor:pointer;font:inherit;font-size:13px}}
button.on{{background:var(--acc);border-color:var(--acc);color:#fff}}
article{{display:flex;gap:1rem;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:1rem;margin-bottom:.6rem}}
.score{{flex:none;width:3.2rem;height:3.2rem;border-radius:10px;display:grid;place-items:center;font-weight:700;font-size:1.15rem;border:2px solid}}
.hi{{color:var(--hi)}}.mid{{color:var(--mid)}}.lo{{color:var(--lo)}}
.title{{font-weight:600;font-size:1.05rem;color:var(--fg);text-decoration:none}}.title:hover{{color:var(--acc);text-decoration:underline}}
.meta,.why{{color:var(--mut);font-size:13px}}.meta a{{color:var(--acc)}}.tag{{background:#16a34a22;color:var(--hi);border-radius:6px;padding:0 .4rem;margin-left:.3rem;font-size:12px}}
.skills{{margin-top:.35rem}}.sk{{display:inline-block;font-size:12px;border:1px solid var(--line);border-radius:6px;padding:0 .4rem;margin:0 .25rem .25rem 0;color:var(--mut)}}
[hidden]{{display:none!important}}select{{padding:.45rem .6rem;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);font:inherit;font-size:13px}}
.count{{color:var(--mut);font-size:13px;margin:-.4rem 0 .6rem}}.empty{{color:var(--mut)}}footer{{color:var(--mut);font-size:12px;margin-top:2rem}}
</style>
<h1>{len(new_rows)} new job matches</h1>
<p class=sub>{datetime.now():%A %d %B %Y, %H:%M} · {stats['collected']} jobs scanned from {stats['sources']} sources · {total_in_tracker} in your tracker (jobs_tracker.csv)</p>
<div class=profile><b>Resume</b><span>{html.escape(profile.name or '—')}</span><b>Looking for</b><span>{html.escape(roles or '—')}</span>
<b>Level</b><span>{html.escape(level)}</span><b>Where</b><span>{html.escape(where)}{' · remote OK' if profile.remote else ''}</span>
<b>Top skills</b><span>{html.escape(', '.join(list(profile.skills)[:12]))}</span></div>
<div class=bar><input id=q type=search placeholder="Filter by title, company, skill, city…" autofocus>
<select id=sort aria-label="Sort by"><option value=score>Best match</option><option value=posted>Newest posted</option>
<option value=company>Company A–Z</option><option value=title>Title A–Z</option></select>{chips}</div>
<p class=count id=count></p>
<main id=list>{body}</main>
<p class=empty id=none hidden>No matches for this filter.</p>
<footer>Generated by job-hunter. Scores are a starting point. Read each posting before you apply.</footer>
<script>
const q=document.getElementById('q'),sel=document.getElementById('sort'),list=document.getElementById('list'),
count=document.getElementById('count'),none=document.getElementById('none'),
items=[...document.querySelectorAll('#list article')],btns=[...document.querySelectorAll('.bar button')];
let kind=null;
function filter(){{
  const terms=q.value.toLowerCase().trim().split(/\s+/).filter(Boolean);let n=0;
  items.forEach(a=>{{const ok=terms.every(t=>a.dataset.q.includes(t))&&(!kind||a.dataset.kind===kind);a.hidden=!ok;if(ok)n++}});
  count.textContent=items.length?`Showing ${{n}} of ${{items.length}}`:'';none.hidden=!items.length||n>0;
}}
function sort(){{
  const k=sel.value,num=a=>+a.dataset.score||0;
  const cmp={{score:(a,b)=>num(b)-num(a),posted:(a,b)=>(b.dataset.posted||'').localeCompare(a.dataset.posted||'')||num(b)-num(a),
    company:(a,b)=>a.dataset.company.localeCompare(b.dataset.company)||num(b)-num(a),
    title:(a,b)=>a.dataset.title.localeCompare(b.dataset.title)||num(b)-num(a)}}[k];
  [...items].sort(cmp).forEach(a=>list.appendChild(a));
}}
q.addEventListener('input',filter);sel.addEventListener('change',()=>{{sort();filter()}});
btns.forEach(b=>b.addEventListener('click',()=>{{kind=kind===b.dataset.k?null:b.dataset.k;
  btns.forEach(x=>x.classList.toggle('on',x.dataset.k===kind));filter()}}));
sort();filter();
</script></html>""", encoding="utf-8")
