"""HTTP interface for the job feed."""
from functools import lru_cache
from pathlib import Path
from typing import Optional

from fastapi import FastAPI

from jobfeed.feed import load, search

app = FastAPI(
    title="Job Feed API",
    description="Search fictional job posts by city, role and fresher eligibility.",
    version="1.0.0",
)
DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"


@lru_cache(maxsize=1)
def get_jobs():
    """Read the static dataset once per process, regardless of working directory."""
    return load(DATA_PATH)


@app.get("/")
def index():
    return {"service": "Job Feed API", "docs": "/docs", "example": "/jobs?city=Pune&q=analyst"}


@app.get("/jobs")
def list_jobs(
    city: Optional[str] = None,
    q: Optional[str] = None,
    fresher_only: bool = True,
):
    """Return matching job records, newest first. Freshers only by default."""
    return search(get_jobs(), city=city, role_contains=q, fresher_only=fresher_only)
