import pytest

from job_hunter.resume import date_ranges, load_resume, split_sections
from conftest import EXAMPLES, TODAY

CASES = [
    # file, name, level, student, country, city, expected first role
    ("senior_backend_engineer_us.txt", "Jordan Rivera", "senior", False, "us", "austin", "backend"),
    ("data_scientist_uk.md", "Amelia Clarke", "mid", False, "gb", "london", "data_scientist"),
    ("cs_student_india.txt", "Aarav Kulkarni", "entry", True, "in", "bengaluru", "fullstack"),
    ("registered_nurse_us.txt", "Dana Okafor", "senior", False, "us", "chicago", "healthcare"),
    ("marketing_specialist_canada.pdf", "Maya Thompson", "mid", False, "ca", "toronto", "marketing"),
    ("product_designer_germany.docx", "Lukas Brandt", "senior", False, "de", "berlin", "product_designer"),
]


@pytest.mark.parametrize("fn,name,level,student,country,city,role", CASES)
def test_profiles_from_example_resumes(profile_for, fn, name, level, student, country, city, role):
    p = profile_for(fn)
    assert p.name == name
    assert p.level == level
    assert p.student is student
    assert p.country == country
    assert p.cities == [city]
    assert p.roles[0] == role
    assert len(p.skills) >= 5


def test_skills_are_specific_to_the_field(profile_for):
    nurse = profile_for("registered_nurse_us.txt")
    assert {"nursing", "bls", "triage"} <= set(nurse.skills)
    assert "python" not in nurse.skills
    dev = profile_for("senior_backend_engineer_us.txt")
    assert {"go", "kubernetes", "postgresql", "kafka"} <= set(dev.skills)


def test_name_is_not_a_skill(profile_for):
    # "Maya" is also a 3D package; the bare word must not count as a skill
    assert "3d modeling" not in profile_for("marketing_specialist_canada.pdf").skills


def test_pdf_and_docx_readers():
    assert "Maya Thompson" in load_resume(EXAMPLES / "marketing_specialist_canada.pdf")
    assert "Lukas Brandt" in load_resume(EXAMPLES / "product_designer_germany.docx")


def test_unsupported_format(tmp_path):
    f = tmp_path / "cv.doc"
    f.write_bytes(b"x")
    with pytest.raises(ValueError):
        load_resume(f)


@pytest.mark.parametrize("text,months", [
    ("Engineer  Jan 2020 – Present", 83),
    ("Engineer  03/2019 - 06/2021", 28),
    ("Engineer  2019 - 2021", 36),
    ("Engineer  June 2026 – July 2026", 2),
    ("Engineer  Sept 2018 to Aug 2019", 12),
])
def test_date_ranges(text, months):
    (a, b, _), = list(date_ranges(text, TODAY))
    assert b - a + 1 == months


def test_sections():
    s = split_sections("Jane Doe\nEXPERIENCE\nDev at X\nEducation\nBSc\nTechnical Skills\nPython")
    assert s["experience"].strip() == "Dev at X" and s["education"].strip() == "BSc" and "Python" in s["skills"]


def test_overrides(profile_for):
    p = profile_for("data_scientist_uk.md", level="senior", roles=["Product Analyst", "Quant Researcher"],
                    locations=["Manchester"], remote=False)
    assert p.level == "senior" and not p.student
    assert p.roles[0] == "data_analyst"                 # "Product Analyst" resolves to a known family
    assert "Quant Researcher" in p.custom_titles        # unknown titles are kept as free text
    assert p.cities == ["manchester"] and p.remote is False


def test_student_override(profile_for):
    p = profile_for("senior_backend_engineer_us.txt", level="student")
    assert p.student and set(p.wanted_levels()) == {0, 1}
