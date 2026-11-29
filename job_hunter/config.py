"""Default settings. Anything here can be overridden in config.json (see config.example.json)."""
import copy
import json
import os
from pathlib import Path

DEFAULTS = {
    # --- you
    "resume": None,                 # path to resume (CLI argument wins)
    "roles": [],                    # e.g. ["Data Analyst", "Product Manager"]; empty = detect from resume
    "roles_exclusive": False,       # true = only the roles above, ignore detected ones
    "level": "auto",                # auto | student | entry | mid | senior | lead | executive
    "country": "",                  # ISO code or name; empty = detect from resume
    "locations": [],                # preferred cities; empty = city found on resume
    "remote": True,                 # include remote jobs open to your country
    "anywhere_in_country": True,    # include on-site jobs elsewhere in your country
    "relocate": False,              # include on-site jobs in other countries (low score)
    "extra_skills": [],             # skills to add even if the resume doesn't mention them
    "ignore_skills": [],            # skills to ignore
    "exclude_title_words": [],      # drop jobs whose title contains any of these
    "exclude_companies": [],
    # --- search
    "min_score": 55,
    "max_age_days": 30,
    "sources": [],                  # empty = all; or e.g. ["greenhouse", "remotive"]
    "replace_company_boards": False,  # true = use only the boards in your config.json
    "company_boards": {
        "greenhouse": ["stripe", "gitlab", "datadog", "databricks", "figma", "discord", "reddit", "dropbox",
                       "pinterest", "robinhood", "duolingo", "instacart", "lyft", "affirm", "cloudflare", "asana",
                       "airbnb", "coinbase", "okta", "mongodb", "elastic", "twilio", "samsara", "gusto",
                       "squarespace", "groww", "druva", "inmobi", "rubrik", "hackerrank"],
        "lever": ["meesho", "paytm", "cred", "hevodata", "mindtickle", "wealthfront"],
        "ashby": ["openai", "notion", "ramp", "linear", "supabase", "posthog", "zapier", "deliveroo",
                  "multiverse", "lemonade", "sarvam", "atlan"],
        "smartrecruiters": ["ServiceNow", "BoschGroup", "Swiggy", "Freshworks", "Ubisoft2"],
    },
    "internshala_categories": [],   # empty = derived from your roles and cities
    "internshala_pages": 1,
    "jsearch_queries": 3,           # role queries sent to JSearch (each uses API quota)
    # --- output
    "output_dir": "results/{resume}",
    "report_limit": 150,
}


def _merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def load_config(path=None):
    """Defaults, overlaid with config.json (explicit path, or ./config.json if present)."""
    cfg = copy.deepcopy(DEFAULTS)
    p = Path(path) if path else Path("config.json")
    if p.exists():
        user = json.loads(p.read_text(encoding="utf-8"))
        user = {k: v for k, v in user.items() if not k.startswith("_")}   # "_comment" keys
        boards = {k: v for k, v in (user.pop("company_boards", None) or {}).items() if not k.startswith("_")}
        cfg = _merge(cfg, user)
        for kind, slugs in boards.items():      # your companies are added to the defaults
            base = [] if cfg.get("replace_company_boards") else cfg["company_boards"].get(kind, [])
            cfg["company_boards"][kind] = list(dict.fromkeys(base + list(slugs)))
        cfg["_config_path"] = str(p.resolve())
    elif path:
        raise FileNotFoundError(f"Config not found: {path}")
    return cfg


def load_env(*dirs):
    """Read KEY=value lines from .env files (doesn't override real environment variables)."""
    for d in dirs:
        f = Path(d) / ".env"
        if f.exists():
            for line in f.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip().removeprefix("export ").strip(), v.strip().strip("\"'"))
