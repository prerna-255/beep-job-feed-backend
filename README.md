# Job Feed API — Beep engineering task

Backend track implementation for the supplied Python starter repository. The API searches the fictional job feed using a city, a role keyword and fresher eligibility.

## Run locally

Python 3.13 was used for verification. From the repository root:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS/Linux: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements-dev.txt
pytest -q
python -m uvicorn main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to explore the API.

## API

`GET /jobs` returns a JSON array sorted newest first. All parameters are optional.

| Parameter | Default | Behavior |
| --- | --- | --- |
| `city` | None | Exact city match after case, whitespace and alias normalization |
| `q` | None | Case-insensitive substring of the job title |
| `fresher_only` | `true` | When true, only jobs accepting 0 or 1 years of experience |

Examples (open in a browser or use Swagger):

- `http://127.0.0.1:8000/jobs`
- `http://127.0.0.1:8000/jobs?city=Pune&q=analyst`
- `http://127.0.0.1:8000/jobs?city=Bangalore`
- `http://127.0.0.1:8000/jobs?fresher_only=false`
- `http://127.0.0.1:8000/jobs?q=astronaut` (returns `[]`)

Example response for `GET /jobs?city=Pune&q=analyst` using the supplied dataset:

```json
[
  {
    "id": "J156",
    "title": "Data Analyst",
    "company": "Acme Labs",
    "city": "Pune",
    "experience": "0-2 yrs",
    "posted_on": "2026-11-13",
    "url": "https://jobs.example.com/156"
  }
]
```

## Implementation

`jobfeed/feed.py` remains the pure Python business logic, independent of FastAPI. `main.py` loads the static dataset once per process and delegates filtering to `search()`.

- Experience ranges use their lowest integer; fresher and internship labels mean zero years.
- Duplicate identity is normalized company + title + city, not URL. The first record wins, preserving the starter behavior.
- City aliases are applied consistently during deduplication and filtering.
- `search()` preserves input records and sorts copies by `posted_on` (ISO date strings); equal dates preserve input order and missing dates sort last.
- Empty filters are treated as no filter; no matches return an empty array.

The supplied dataset has 325 raw records, 231 distinct records and 164 fresher-eligible records after deduplication.

## Test results

`pytest -q`: **16 passed** locally (3 original tests + 13 additional tests). The supplied tests and JSON dataset were not edited. The additional tests cover combined filters, aliases, case-insensitive search, sorting, no matches, input immutability and HTTP behavior.

## Deploy (optional)

The root `main.py` exports a FastAPI `app`, and runtime dependencies are in `requirements.txt`. Vercel supports this layout without a custom build command.

1. Push the contents of this directory to a public GitHub repository.
2. Import it at https://vercel.com/new and deploy, using the repository root.
3. Verify the deployed `/docs` and `/jobs?city=Pune&q=analyst` URLs in a private browser window.

See https://vercel.com/docs/frameworks/backend/fastapi. Public deployment has not yet been verified. No live URL is claimed.

## Scope and limitations

This is a small static-data exercise, not a production job board. Links and postings are fictional. The original first-record duplicate policy can discard a later post with different experience or date. No live data updates, pagination, authentication or frontend were added. See `NOTES.md` for the concise change log.
