import re
from src.scraper import Job


def parse_experience_years(exp_text: str) -> int:
    if not exp_text:
        return 0
    if "应届" in exp_text:
        return 0
    if "经验不限" in exp_text or "不限" in exp_text:
        return 0
    m = re.search(r"(\d+)[-~](\d+)", exp_text)
    if m:
        return int(m.group(2))
    m = re.search(r"(\d+)年", exp_text)
    if m:
        return int(m.group(1))
    return 99


def filter_jobs(jobs: list[Job], target_districts: list[str], max_exp_years: int) -> list[Job]:
    matched: list[Job] = []
    for job in jobs:
        exp_years = parse_experience_years(job.experience)
        if exp_years > max_exp_years:
            continue
        location_ok = any(d in job.location for d in target_districts)
        if not location_ok:
            continue
        matched.append(job)
    return matched
