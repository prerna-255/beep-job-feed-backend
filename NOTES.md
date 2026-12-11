# Notes
- City alias lookup was case-sensitive; I now normalize case and whitespace before lookup.
- Experience parsing used the last number, so 0–2 and 1–3 year roles were wrongly excluded; I now use the minimum.
- Duplicate keys used raw text; I now compare normalized company, title and city, ignoring URLs and retaining the first record.
- Added case-insensitive search, optional fresher filtering, newest-first sorting and a FastAPI GET /jobs endpoint.
- Added pytest configuration to fix a local import error; the original tests and data are unchanged.
- Discarded the old case-sensitive keys and last-number parsing; kept the existing dedupe-first behavior.
- All 16 local tests pass (3 original, 13 added); hidden tests and public deployment have not been verified.
- The dataset is fictional and static; no database, pagination or frontend was added.
