import pytest

from job_hunter.matching import evaluate
from job_hunter.textutil import find_skills, remote_restriction_ok, required_years, title_families, title_level

CFG = {"max_age_days": 30}
BACKEND_DESC = ("We build payment systems in Go and PostgreSQL on Kubernetes and AWS. You will design distributed "
                "systems, microservices, Kafka pipelines and gRPC APIs. 5+ years of experience required. " * 2)


@pytest.mark.parametrize("title,level", [
    ("Software Engineering Intern", 0), ("Summer Analyst 2027", 0), ("Junior Data Analyst", 1),
    ("Software Engineer I", 1), ("Associate Product Manager", 1), ("Data Scientist", None),
    ("Software Engineer II", 2), ("Senior Backend Engineer", 3), ("Sr. Product Designer", 3),
    ("Staff Software Engineer", 4), ("Lead UX Designer", 4), ("Director of Marketing", 5),
    ("Staff Accountant", None), ("HR Business Partner", None),
])
def test_title_level(title, level):
    assert title_level(title) == level


@pytest.mark.parametrize("title,family", [
    ("Frontend Software Engineer", "frontend"), ("Senior Data Scientist", "data_scientist"),
    ("Marketing Analyst", "data_analyst"), ("Product Marketing Manager", "marketing"),
    ("Registered Nurse - ICU", "healthcare"), ("Account Executive, SMB", "sales"),
    ("Manager, Software Engineering (Marketing)", "backend"), ("Senior Product Designer", "product_designer"),
])
def test_title_families(title, family):
    assert family in title_families(title)[0]


@pytest.mark.parametrize("loc,country,ok", [
    ("remote", "in", True), ("worldwide", "gb", True), ("anywhere (utc-3 to utc+3)", "de", True),
    ("remote - us", "us", True), ("remote - us", "gb", False), ("usa", "in", False),
    ("argentina", "gb", False), ("emea", "de", True), ("emea", "us", False), ("europe", "gb", True),
    ("apac", "in", True), ("canada, united states", "ca", True), ("ukraine", "gb", False),
])
def test_remote_restrictions(loc, country, ok):
    assert remote_restriction_ok(loc, country) is ok


def test_ambiguous_short_skills():
    assert "c" not in find_skills("Reporting to the C-suite on R&D budgets")
    assert "r" not in find_skills("Reporting to the C-suite on R&D budgets")
    assert {"c", "r", "go"} <= set(find_skills("Languages: C, R, Go"))
    assert "rest api" not in find_skills("and the rest of the team")
    assert "c++" in find_skills("Strong C++ skills") and "c#" in find_skills("C# / .NET")


def test_required_years():
    assert required_years("Requirements: 3+ years of professional experience") == 3
    assert required_years("2-4 yrs experience; ideally 6 years of experience") == 2
    assert required_years("We have been around for 10 years") is None


def test_senior_engineer(profile_for, make_job):
    p = profile_for("senior_backend_engineer_us.txt")
    good = evaluate(make_job("Senior Backend Engineer", "Austin, TX", BACKEND_DESC), p, CFG)
    assert good and good["score"] >= 85 and "kafka" in good["matched_skills"]
    remote_us = evaluate(make_job("Senior Software Engineer", "Remote - US", BACKEND_DESC), p, CFG)
    assert remote_us and remote_us["score"] < good["score"]          # city beats remote
    assert evaluate(make_job("Account Executive", "Austin, TX", "Sell SaaS. CRM, quota."), p, CFG) is None
    assert evaluate(make_job("Software Engineering Intern", "Austin, TX", BACKEND_DESC), p, CFG) is None
    assert evaluate(make_job("Senior Backend Engineer", "Remote - India", BACKEND_DESC, remote=True), p, CFG) is None
    assert evaluate(make_job("Senior Backend Engineer", "Berlin, Germany", BACKEND_DESC), p, CFG) is None
    assert evaluate(make_job("Senior Backend Engineer", "Berlin, Germany", BACKEND_DESC), p,
                    {**CFG, "relocate": True}) is not None


def test_student(profile_for, make_job):
    p = profile_for("cs_student_india.txt")
    desc = "Build React and Node.js features with TypeScript, MongoDB and Express. PPO for top performers."
    m = evaluate(make_job("Full Stack Developer Intern", "Bengaluru, Karnataka, India", desc), p, CFG)
    assert m and m["kind"] == "Internship" and m["conversion"] and m["score"] >= 85
    assert evaluate(make_job("Senior Full Stack Developer", "Bengaluru", desc), p, CFG) is None
    assert evaluate(make_job("Full Stack Developer", "Bengaluru", desc), p, CFG) is None      # level unknown
    assert evaluate(make_job("Junior Full Stack Developer", "Pune, India", desc + " 3+ years of experience"),
                    p, CFG) is None
    assert evaluate(make_job("Full Stack Intern", "Mumbai, India", desc), p, CFG)["score"] < m["score"]


def test_other_fields_do_not_leak(profile_for, make_job):
    nurse = profile_for("registered_nurse_us.txt")
    rn = evaluate(make_job("Registered Nurse - Emergency Department", "Chicago, IL",
                           "Triage, patient care, Epic EHR, BLS/ACLS required."), nurse, CFG)
    assert rn and rn["score"] >= 80
    assert evaluate(make_job("Software Engineer", "Chicago, IL", "Python, Kubernetes"), nurse, CFG) is None
    marketer = profile_for("marketing_specialist_canada.pdf")
    assert evaluate(make_job("Manager, Software Engineering (Marketing)", "Toronto, ON",
                             "Lead engineers building marketing tools in Java and React."), marketer, CFG) is None


def test_skill_overlap_drives_ranking(profile_for, make_job):
    p = profile_for("data_scientist_uk.md")
    strong = evaluate(make_job("Data Scientist", "London, UK", "Python, SQL, scikit-learn, A/B testing, statistics, "
                                                              "time series forecasting, Airflow, Tableau." * 3), p, CFG)
    weak = evaluate(make_job("Data Scientist", "London, UK", "You will use Java and Scala on Hadoop with "
                                                            "Python sometimes." * 3), p, CFG)
    assert strong["score"] > weak["score"]


def test_exclusions(profile_for, make_job):
    p = profile_for("data_scientist_uk.md")
    j = make_job("Data Scientist, Ads", "London", "Python SQL statistics " * 20, company="BadCorp")
    assert evaluate(j, p, {**CFG, "exclude_title_words": ["ads"]}) is None
    assert evaluate(j, p, {**CFG, "exclude_companies": ["badcorp"]}) is None
