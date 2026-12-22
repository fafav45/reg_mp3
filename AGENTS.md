# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Commands
- Tests: `python -m pytest -q` ; single test: `python -m pytest tests/test_client.py::test_login_success -q`. All HTTP is mocked (`patch.object(requests.Session, ...)`), no network needed. No linter/formatter is configured.
- Main script: `python mp3-reg.py [--file=<csv>]` (hits the real API; needs `.env`). Exit codes: 0 ok, 2 invalid/missing CSV, 3 connection/auth failure.
- Config comes from `.env` (see `.env.example`), loaded by `load_dotenv()` in `cnd_client/config.py`. It does NOT override variables already set in the shell, so a stale `$env:CND_PASSWORD` silently wins over `.env`.

## API quirks (swagger.json is wrong/incomplete, verified against the live server)
- `/files` and other endpoints reject the `access_token` header that `CNDClient._get_auth_headers()` sends: after `login()`, `mp3-reg.py` adds `client.session.headers["access-token"]` (hyphen).
- `CNDClient.download_file()` calls `/Download/{id}` and gets 404. The working URL is lowercase `/download/{id}`; `mp3-reg.py` calls it directly instead. `cnd_client` was deliberately left unmodified.
- `/Download` needs the numeric `fichier_id`, not the CSV ID (`DUO6`, `GRP28`...). Get it from `GET /groups|duets|individuals/<n>` → `entries[0].fichier_id` (null = no MP3 uploaded; ~38 of 67 CSV rows).
- Server responses are not UTF-8 clean in some fields (accents garbled).
- A wrong `CND_BASE_URL` can return HTTP 200 with an HTML page (no token), not an error.

## mp3-reg.py conventions
- CSV: `;` separator, header `ID;PASSAGE;RANG`, PASSAGE = 4 digits kept as string (leading zeros). Whole file is validated before any API call. `input/passagesImposesMp3.csv` has a different format and is rejected.
- Output name is `<passage>.<rang>_<ID>.mp3` in `output/`. ID3 tags are fully wiped then rewritten: `TIT2`=ID, `TRCK`=passage WITHOUT leading zeros (`0300` is read as octal 192 by some players).
- Input CSV resolution: `--file` > `CND_CSV_FILENAME` (.env) > `passagesMp3.csv`, bare names looked up in `input/`.
- Console is forced to UTF-8 (`stdout.reconfigure`) for Windows; messages and docstrings are in French.

## Code style (observed)
- `cnd_client/models.py`: all models inherit `BaseModelFlexible` (`extra="allow"`), camelCase API fields mapped with `Field(alias=...)`, everything `Optional`.
- Errors: raise subclasses of `CNDError` (`cnd_client/exceptions.py`); `_handle_response` maps 401/403 → `CNDAuthenticationError`, 404 → `CNDNotFoundError`.
- Scripts in `examples/` and `mp3-reg.py` insert the repo root into `sys.path` instead of relying on installation.
