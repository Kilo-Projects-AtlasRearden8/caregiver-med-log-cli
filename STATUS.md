# STATUS - MedLog

## What was built
MedLog: a local-first Python CLI for caregivers tracking a loved one's medications, doses, and appointments. Data lives in a JSON storage file chosen by the user (default `medlog.json`); no accounts, no internet, no API keys. Includes CSV export for sharing records with a doctor, an MIT license, a warm beginner-friendly README with copy-paste usage commands, 20 automated tests (model, storage, and CLI integration), and an education-only/not-medical-advice disclaimer.

## Files
- `idea.md` — product idea and verdict (VERDICT: BUILD)
- `medlog/__init__.py` — package marker
- `medlog/__main__.py` — `python3 -m medlog` entry point
- `medlog/cli.py` — argparse CLI: add-med, log-dose, list, add-appt, upcoming, export-csv, plus `--version`
- `medlog/models.py` — Medication, DoseLog, Appointment models; dose/time/date parsing; next-dose and days-until logic
- `medlog/storage.py` — JSON save/load with round-trip
- `tests/test_medlog.py` — 20 unittest tests (dose logic, date logic, parsers, storage round-trip, CLI integration)
- `README.md` — warm beginner-friendly description, medical disclaimer, Usage section with copy-paste commands, command reference, local-first note, Asdale Dynamics, LLC credit, license pointer
- `LICENSE` — MIT, copyright line exactly `Copyright (c) 2026 Asdale Dynamics, LLC`
- `.gitignore` — excludes `__pycache__`, `*.pyc`
- `STATUS.md` — this file

## How to run
Requires Python 3.8+ (verified with Python 3.13.5). No dependencies to install.

```bash
python3 -m medlog --storage medlog.json add-med "Lisinopril" "10 mg" "08:00,20:00"
python3 -m medlog --storage medlog.json log-dose "Lisinopril"
python3 -m medlog --storage medlog.json log-dose "Lisinopril" --skipped
python3 -m medlog --storage medlog.json add-appt "Cardiology" "2027-01-15" --time "10:30" --notes "Dr. Patel"
python3 -m medlog --storage medlog.json list
python3 -m medlog --storage medlog.json upcoming
python3 -m medlog --storage medlog.json export-csv medlog_export.csv
python3 -m medlog --version
```

## Verification results
- `python3 -m unittest discover -s tests` — 20 tests, OK (passes offline, standard library only)
- CLI smoke test — add-med, log-dose (taken/skipped), add-appt, list, upcoming, export-csv, --version all executed successfully; CSV written with correct headers and rows
- LICENSE copyright line verified exact: `Copyright (c) 2026 Asdale Dynamics, LLC`
- README credits Asdale Dynamics, LLC; test command uses `python3`
- No `.github/workflows` directory; no secrets, API keys, or personal data in any file

## Known gaps
- No GUI; CLI only
- Storage path is a flat JSON file (no concurrent-write locking; single caregiver use)
- No reminder/notifications system (by design: local-first CLI)
- `python` command is not available on this box; commands use `python3`
- Education only: not a substitute for medical advice

## Git
Initialized locally, three commits on `main`. No remote, no push.
