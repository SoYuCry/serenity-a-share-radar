# Repository Guidelines

## Project Structure & Module Organization

This repository contains a single Python scraper plus generated archive outputs.

- `x_scraper.py` — main script for fetching an X/Twitter user timeline through X web GraphQL endpoints and writing JSON/CSV output.
- `README.md` — usage notes, credential setup, and safety guidance.
- `tweets_<screen_name>.json` — structured scrape output.
- `tweets_<screen_name>.csv` — spreadsheet-friendly output.
- `tweets_<screen_name>_readable.txt` — human-readable archived tweets when present.
- `.omx/` — local automation/runtime state; do not edit unless working on OMX state intentionally.

Keep generated data files named with the `tweets_<screen_name>.*` pattern so multiple account archives remain easy to distinguish.

## Build, Test, and Development Commands

No build step is required. Use Python 3.10+.

```powershell
python -m pip install requests
python x_scraper.py
python -m py_compile x_scraper.py
```

- `pip install requests` installs the only runtime dependency currently used by the script.
- `python x_scraper.py` runs the scraper using the constants configured near the top of the file.
- `py_compile` performs a quick syntax check before committing changes.

## Coding Style & Naming Conventions

Follow standard Python style: 4-space indentation, clear function names, and constants in `UPPER_SNAKE_CASE` for user-editable configuration such as `SCREEN_NAME`, `AUTH_TOKEN`, `CT0`, and `MAX_PAGES`. Keep network request construction and response parsing in separate functions. Prefer small, focused helpers over adding framework structure.

Use UTF-8 for source and outputs. Be careful when editing Chinese comments or README text; verify encoding before saving.

## Testing Guidelines

There is no formal test suite yet. For logic changes, add focused tests under `tests/` using `pytest`, especially for response parsing (`parse_page`) and output formatting (`save`). Name tests `test_<behavior>.py`. Avoid live X network calls in tests; use saved or minimal mocked JSON fixtures.

Run at minimum:

```powershell
python -m py_compile x_scraper.py
```

## Commit & Pull Request Guidelines

No Git history is present in this checkout, so use concise, imperative commit subjects such as `Harden tweet parsing` or `Document credential setup`. Pull requests should include: what changed, why, how it was verified, and whether generated tweet archives were intentionally updated.

## Security & Configuration Tips

Never commit real `auth_token` or `ct0` values. Keep placeholders in shared code, rotate credentials after scraping if needed, and respect X terms and rate limits. Generated archives may contain public but sensitive content; review before sharing.
