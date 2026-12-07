# MedLog

Local-first medication and appointment tracker for caregivers. A small Python CLI that stores medications, dose history, and appointments in a local JSON file and exports CSV so caregivers can share records with a doctor.

**Education only. Not medical advice.** This tool helps you keep records; it does not diagnose, prescribe, or replace care from a qualified health professional. Always consult your doctor or pharmacist about medications, doses, and schedules.

## Usage

Requires Python 3.8+. No packages to install — it uses only the standard library.

```bash
# Run from the project folder
python3 -m medlog --storage medlog.json add-med "Lisinopril" "10 mg" "08:00,20:00"
python3 -m medlog --storage medlog.json log-dose "Lisinopril"
python3 -m medlog --storage medlog.json log-dose "Lisinopril" --skipped
python3 -m medlog --storage medlog.json list
python3 -m medlog --storage medlog.json add-appt "Cardiology" "2027-01-15" --time "10:30" --notes "Dr. Patel"
python3 -m medlog --storage medlog.json upcoming
python3 -m medlog --storage medlog.json export-csv medlog_export.csv
```

Commands:

| Command | What it does |
|---------|--------------|
| `add-med NAME DOSE SCHEDULE` | Add a medication (schedule like `"08:00,20:00"`) |
| `log-dose NAME [--when ISO] [--skipped]` | Record a dose taken or skipped |
| `list` | Show medications, next doses, and appointments |
| `add-appt TITLE DATE [--time HH:MM] [--notes TEXT]` | Add an appointment |
| `upcoming` | Show upcoming appointments and next doses |
| `export-csv PATH` | Export all records to CSV |

Run the automated tests:

```bash
python -m unittest discover -s tests
```

## Local-first

No accounts, no internet, no API keys, no personal data collected. All data stays in the JSON storage file you choose, on your own device.

## Credit

Built and published by **Asdale Dynamics, LLC** (Indiana, formed October 2026) — beginner-friendly AI education, books, and practical tools. `Copyright (c) 2026 Asdale Dynamics, LLC`

## License

MIT. See LICENSE.
