"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = " ".join(city.split()).casefold()
    return CITY_ALIASES.get(c, c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove repeated company + title + normalized city; keep the first post."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Search cleaned jobs by exact normalized city and title substring.

    Preserve the first occurrence of a duplicate, as in fresher_feed.
    Results are copies, sorted by ISO posted_on date (newest first).
    """
    target_city = normalize_city(city) if city and city.strip() else None
    query = role_contains.strip().casefold() if role_contains else ""
    candidates = (
        fresher_feed(jobs) if fresher_only
        else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    )
    matches = [
        j for j in candidates
        if (target_city is None or j["city"] == target_city)
        and query in j["title"].casefold()
    ]
    return sorted(matches, key=lambda j: j.get("posted_on") or "", reverse=True)
