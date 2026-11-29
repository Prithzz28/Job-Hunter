# 🎯 Job Hunter

**Give it your resume. Get a ranked list of jobs that actually fit you.**

Job Hunter reads your resume (PDF, DOCX, TXT or Markdown), works out what you do, how senior you are and
where you live, then searches **12 job sources and 50+ company career pages** and scores every posting
against *your* skills. You get a clean report, and a tracker spreadsheet that remembers what you've
already seen.

Works for **any field**: software, data, design, marketing, sales, finance, nursing, teaching and more.
It also works at **any level**, from student internships to staff roles, in **any country**.

[![tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)
![no account needed](https://img.shields.io/badge/accounts-none%20needed-brightgreen)

<p align="center"><img src="docs/report-screenshot.png" width="760" alt="Job Hunter report: ranked job matches with scores, reasons and matching skills"></p>

```console
$ job-hunter resume.pdf

Name:      Amelia Clarke
Roles:     Data Scientist, ML / AI Engineer, Data / Business Analyst
Level:     mid (~5.4 yrs)
Location:  London · United Kingdom · remote OK
Skills:    a/b testing, time series, python, scikit-learn, mlops, airflow, tableau, pandas …

Searching...
  greenhouse        6607 jobs  (3s)
  ashby             1479 jobs  (2s)
  arbeitnow          900 jobs  (2s)
  …
9805 collected -> 9560 unique -> 29 matches scoring 55+

   86  Data Scientist                              Jobskey Consultancy   Worldwide
   83  Senior Data Scientist - Business Operations Deliveroo             London
   79  AI Engineer - Remote                        Huzzle                United Kingdom
```

## Why use it

- **Zero setup.** No accounts, no API keys, no scraping logins. Point it at your resume and go.
- **It reads *your* resume.** Skills, target roles, seniority (from your dates) and location are all detected.
  You can override anything with a flag.
- **Filters out the noise.** Wrong field, wrong level ("Senior" when you're a student, "Intern" when you have
  10 years), "Remote (US only)" when you're in India, and "5+ years required" postings are dropped before you see them.
- **Explains every score.** For example: *"Data Scientist · 11 matching skills · remote · asks 3+ yrs"*.
- **Remembers.** `jobs_tracker.csv` keeps your *Status* and *Notes* columns between runs, and only new jobs show
  up in the report. Run it every morning.
- **Private by design.** Your resume never leaves your machine. Sources only receive job titles and your city.
- **Never applies for you.** You review, you click Apply.

## Quick start

```bash
git clone https://github.com/<Github_username>/job-hunter.git
cd job-hunter
pip install ".[pdf]"            # or: pip install -r requirements.txt

job-hunter path/to/resume.pdf   # or without installing: python3 job_hunter.py path/to/resume.pdf
```

Open `results/<resume-name>/report.html`. That's it.

**Windows (PowerShell or Command Prompt):** the same steps work. Use `py` instead of `python3`:

```powershell
git clone https://github.com/<Github_username>/job-hunter.git
cd job-hunter
py -m pip install ".[pdf]"
py -m job_hunter C:\path\to\resume.pdf      # or: job-hunter C:\path\to\resume.pdf
start results\<resume-name>\report.html
```

If `job-hunter` isn't found after installing, pip's Scripts folder isn't on your PATH; `py -m job_hunter` always works.

Try it with one of the sample resumes first:

```bash
job-hunter examples/resumes/cs_student_india.txt --profile    # just show what it detected
job-hunter examples/resumes/registered_nurse_us.txt
```

## Usage

```bash
job-hunter resume.pdf                                   # detect everything
job-hunter resume.pdf --profile                         # show the detected profile and stop
job-hunter cv.docx --location "Berlin,Hamburg"          # preferred cities
job-hunter cv.docx --no-remote                          # on-site / hybrid only
job-hunter cv.txt  --roles "Data Analyst,Product Analyst" --level entry
job-hunter cv.pdf  --level student                      # internships + graduate roles
job-hunter cv.pdf  --relocate                           # also show jobs abroad
job-hunter cv.pdf  --sources greenhouse,lever,remotive --min-score 65
job-hunter cv.pdf  --all                                # re-show everything, not only new jobs
```

| Output | What it is |
|---|---|
| `report.html` | The new matches from this run: searchable and filterable, with scores and reasons |
| `jobs_tracker.csv` | Every match so far. Edit **status** (Applied / Interview / Rejected…) and **notes**: they're kept |
| `matches.json` | The same data for your own scripts |

## How it works

```
resume.pdf ──► text ──► profile ─────────────► search ─────────► score & filter ──► report.html
                        skills (300+ known)    12 sources,       title fit      30   jobs_tracker.csv
                        role families (28)     queries built     skill overlap  35
                        seniority from dates   from your roles   seniority fit  15
                        city / country         and location      location       15
```

1. **Profile.** Skills are matched against a built-in taxonomy of 300+ skills with aliases (`k8s` → Kubernetes,
   `GA4` → Google Analytics). Skills in your *Skills* section or used in your *Experience* count more. Years of
   experience come from the date ranges on your resume, and your latest job title can override them.
   Your location comes from the header, falling back to your phone's country code.
2. **Search.** Each source gets queries and categories derived from your role families: Remotive's *design*
   category for a designer, Internshala's *backend-development-internship-in-pune* for a CS student in Pune,
   and so on.
3. **Score.** Every job gets 0-100. Jobs from a different field, at a level you wouldn't take, in a place you can't work, or
   asking for far more experience than you have are dropped. The rest are ranked.

## Job sources

| Source | Covers | Key? |
|---|---|---|
| Greenhouse, Lever, Ashby, SmartRecruiters | Career pages of ~50 companies (Stripe, OpenAI, Airbnb, Databricks, Swiggy…). Add your own in config | no |
| [Remotive](https://remotive.com), [RemoteOK](https://remoteok.com), [Himalayas](https://himalayas.app), [Jobicy](https://jobicy.com) | Remote jobs worldwide, all fields | no |
| [Arbeitnow](https://arbeitnow.com) | Europe (mostly Germany) | no |
| [Internshala](https://internshala.com) | Internships in India (students and freshers) | no |
| [JSearch](https://www.openwebninja.com/api/jsearch) | **LinkedIn, Indeed, Glassdoor, Naukri, ZipRecruiter…** via Google Jobs | free tier |
| [Adzuna](https://developer.adzuna.com) | 17 countries, all industries | free |

The free sources are strongest for tech, design, marketing and remote work. **For on-site roles in other fields**
(nursing, teaching, retail, trades…), add the free JSearch or Adzuna key: they cover the big job sites.
Put keys in a `.env` file (see [`.env.example`](.env.example)):

```bash
cp .env.example .env    # then paste your keys
```

## Configuration

Everything works without a config file. To pin your preferences, copy
[`config.example.json`](config.example.json) to `config.json`:

```json
{
  "resume": "resume.pdf",
  "locations": ["Pune", "Bangalore"],
  "level": "student",
  "roles": ["Backend Developer"],
  "exclude_title_words": ["sales", "teacher"],
  "min_score": 60,
  "company_boards": { "greenhouse": ["groww"], "lever": ["meesho"] }
}
```

The company slug is the last part of the careers URL: `boards.greenhouse.io/`**`groww`**, `jobs.lever.co/`**`meesho`**.

## Run it every morning

**Linux / macOS (cron):**
```bash
crontab -e
0 9 * * * cd ~/job-hunter && job-hunter resume.pdf >> run.log 2>&1
```

**Windows:** Task Scheduler → Create Basic Task → Daily → Program `py`, arguments `-m job_hunter C:\path\to\resume.pdf`,
"Start in" set to your `job-hunter` folder (so `config.json` and `results\` are found).

## FAQ

**It detected the wrong role / level / city.** Check with `--profile`, then override with `--roles`, `--level`,
`--location`, or set them in `config.json`. If your field is missing, please open an issue or PR (see below).

**My PDF reads as empty.** Scanned PDFs are images. Export your resume from Word or Google Docs as PDF or DOCX instead.

**Is scraping allowed?** Job Hunter uses public APIs (Greenhouse, Lever, Ashby, SmartRecruiters, Remotive, RemoteOK,
Himalayas, Jobicy, Arbeitnow, Adzuna, JSearch) and Internshala listing pages permitted by its `robots.txt`, with
modest request rates. Please keep it that way.

## Contributing

The knowledge base is plain data in [`job_hunter/taxonomy.py`](job_hunter/taxonomy.py): adding a skill, a job
title or a city is a one-line PR. New job sources are welcome too. See [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
pip install -e ".[dev]" && pytest      # 65 tests, no network needed
```

If Job Hunter helped you land something, a ⭐ helps other job seekers find it.

## License

MIT
