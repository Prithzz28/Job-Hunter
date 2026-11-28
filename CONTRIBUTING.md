# Contributing

Thanks for helping! The most useful contributions are usually small:

## Teach it a new skill, role or city
Everything job-hunter "knows" lives in plain data in [`job_hunter/taxonomy.py`](job_hunter/taxonomy.py):

- **`SKILLS`**: canonical skill → aliases. Prefix an alias with `=` to match it case-sensitively
  (for short names like `=Go` or `=R` that are also ordinary words).
- **`ROLES`**: role families with the title phrases that identify them, the skills that indicate a fit,
  and the search terms / categories each job source should use.
- **`COUNTRIES`**: names, cities, phone code and remote "regions" used for location matching.

If a resume is detected wrongly, add it (anonymised!) to `examples/resumes/` and a case to
`tests/test_resume.py`, then fix the taxonomy until the test passes.

## Add a job source
Add a `src_<name>(profile, cfg)` function to [`job_hunter/sources.py`](job_hunter/sources.py) that returns
a list of `job(...)` dicts, and register it in `SOURCES`. Please only use official APIs or pages the site's
`robots.txt` allows, keep request volume low, and fail quietly (return `[]`) when the source is down.

## Run the tests
```bash
pip install -e ".[dev]"
pytest
```
Tests never touch the network.
