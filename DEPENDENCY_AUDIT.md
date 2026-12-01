# Dependency audit (pip-audit, run on python:3.13, `pip-audit -r requirements.txt`)

## Before (original requirements.txt)
23 raw lines, 5 packages, 5 alerts-by-package (duplicates are the same advisory reported twice):

| Package | Version | Advisories | Fix versions |
|---|---|---|---|
| flask | 3.1.2 | PYSEC-2026-2151 | 3.1.3 |
| werkzeug | 3.1.3 | PYSEC-2026-2046, -2044, -2320, -4312 | 3.1.4, 3.1.5, 3.1.6, 3.1.9 |
| requests | 2.32.4 | PYSEC-2026-2275 | 2.33.0 |
| urllib3 | 2.5.0 | PYSEC-2026-1998, -1994, -1996, -141, -4177, -4175 | 2.6.0, 2.6.0, 2.6.3, 2.7.0, 2.8.0, 2.8.0 |
| pytest | 8.3.5 | PYSEC-2026-1845 | 9.0.3 |

Full output: /out/audit-before.txt (not committed).

## Changes (smallest version that clears every advisory of that package)
- Flask 3.1.2 -> 3.1.3: lowest fixed version of PYSEC-2026-2151.
- Werkzeug 3.1.3 -> 3.1.9: the highest "fix version" among its four advisories is 3.1.9, so any lower version still has one open.
- requests 2.32.4 -> 2.33.0: only fixed version listed for PYSEC-2026-2275 (minor bump).
- urllib3 2.5.0 -> 2.8.0: highest fix among its six advisories (2.8.0).
- pytest 8.3.5 -> 9.0.3: the only fixed version the advisory lists.

## pytest: was it one of the original 5?
Yes. pytest 8.3.5 (PYSEC-2026-1845) is the fifth alert. The 8.x -> 9.x major bump is not a separate discretionary upgrade: no 8.x release is listed as fixed, so 9.0.3 is the smallest fix. It is a test-only dependency (not used at runtime); the 4 tests pass unchanged.

## After
`pip-audit -r requirements.txt` -> "No known vulnerabilities found" (/out/audit-after.txt).
Other pins (MarkupSafe, itsdangerous, click, Jinja2, PyYAML) had no findings and were left unchanged.

## Verification
- Dockerfile image (python:3.13) built; `pytest` 4 passed inside it; container started and GET /health returned 200.
- CI runtime (python 3.12): pip install + pytest, 4 passed.
