from datetime import date
from pathlib import Path

import pytest

from job_hunter.resume import build_profile, load_resume
from job_hunter.sources import job

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples" / "resumes"
TODAY = date(2026, 11, 27)      # pin "today" so experience maths is deterministic


@pytest.fixture
def profile_for():
    def make(filename, **overrides):
        return build_profile(load_resume(EXAMPLES / filename), overrides, today=TODAY)
    return make


@pytest.fixture
def make_job():
    def make(title, location="", description="", source="Lever", remote=False, **kw):
        return job(source, title, kw.pop("company", "Acme"), location, kw.pop("url", f"https://x.test/{title}/{location}"),
                   description, remote=remote, **kw)
    return make
