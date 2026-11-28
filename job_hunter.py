#!/usr/bin/env python3
"""Run Job Hunter without installing it:  python3 job_hunter.py path/to/resume.pdf

After `pip install .` you can use the `job-hunter` command instead.
"""
import sys

from job_hunter.cli import main

if __name__ == "__main__":
    sys.exit(main())
