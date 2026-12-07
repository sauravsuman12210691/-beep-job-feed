"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
from pathlib import Path
import re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

def load(path=DATA_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip().casefold()
    return CITY_ALIASES.get(c, c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]).casefold(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(j for j in jobs if is_fresher(j))
    ]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Return unique matching jobs, sorted by posting date (newest first)."""
    target_city = normalize_city(city) if city is not None else ""
    role = role_contains.strip().casefold() if role_contains is not None else ""
    matches = []
    for job in jobs:
        if fresher_only and not is_fresher(job):
            continue
        job_city = normalize_city(job["city"])
        if target_city and target_city != job_city:
            continue
        if role and role not in job["title"].casefold():
            continue
        matches.append(dict(job, city=job_city))
    matches.sort(key=lambda job: job.get("posted_on") or "", reverse=True)
    return dedupe(matches)
