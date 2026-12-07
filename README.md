# MedLog

A friendly, local-first medication and appointment tracker for caregivers.

MedLog helps you keep track of a loved one's medications, doses, and appointments — all on your own device, with no accounts, no internet, and no API keys. It's built for caregivers who are tired of paper notebooks that get lost, have no reminders, and can't be shared easily with a doctor.

> **Education only. Not medical advice.** MedLog helps you keep records. It does not diagnose, prescribe, or replace care from a qualified health professional. Always talk to your doctor or pharmacist about medications, doses, and schedules.

## Who this is for

Family caregivers — spouses, adult children, or anyone looking after an elderly or ill relative at home — who want a simple, private way to log medications and appointments.

## What it does

- Add medications with a dose and daily schedule (for example, "10 mg at 08:00 and 20:00")
- Log each dose as taken or skipped, with the time
- See all medications, their next doses, and upcoming appointments
- Add appointments with a date, time, and notes
- Export everything to CSV so you can print it or email it to a doctor

Everything is stored in a single JSON file you choose. Nothing leaves your computer.

## Usage

You need Python 3.8 or newer. Nothing else to install — MedLog uses only Python's standard library.

Run every command from the project folder:

```bash
# 1. Add a medication (schedule is comma-separated times)
python3 -m medlog --storage medlog.json add-med "Lisinopril" "10 mg" "08:00,20:00"

# 2. Log a dose as taken
python3 -m medlog --storage medlog.json log-dose "Lisinopril"

# 3. Log a dose as skipped
python3 -m medlog --storage medlog.json log-dose "Lisinopril" --skipped

# 4. See your medications, next doses, and appointments
python3 -m medlog --storage medlog.json list

# 5. Add an appointment
python3 -m medlog --storage medlog.json add-appt "Cardiology" "2027-01-15" --time "10:30" --notes "Dr. Patel"

# 6. See upcoming appointments and next doses
python3 -m medlog --storage medlog.json upcoming

# 7. Export everything to CSV
python3 -m medlog --storage medlog.json export-csv medlog_export.csv
```

### Commands at a glance

| Command | What it does |
|---------|--------------|
| `add-med NAME DOSE SCHEDULE` | Add a medication. SCHEDULE is comma-separated times like `"08:00,20:00"`. Dose like `"10 mg"`. |
| `log-dose NAME [--when ISO] [--skipped]` | Record a dose as taken (default) or skipped. `--when` sets an ISO timestamp; otherwise it is now. |
| `list` | Show all medications, their next doses, and all appointments. |
| `add-appt TITLE DATE [--time HH:MM] [--notes TEXT]` | Add an appointment. DATE is `YYYY-MM-DD`. |
| `upcoming` | Show upcoming appointments and the next dose for each medication. |
| `export-csv PATH` | Export all records to a CSV file you can open in a spreadsheet or share with a doctor. |

Run `python3 -m medlog` with no command to see the help.

## Run the tests

MedLog comes with automated tests for date and dose logic:

```bash
python3 -m unittest discover -s tests
```

## Local-first and private

- No accounts, no sign-up, no internet required
- No API keys, no tracking, no personal data collected
- All data stays in your JSON storage file, on your own device

## Credit

Built and published by **Asdale Dynamics, LLC** (Indiana, formed October 2026) — beginner-friendly AI education, books, and practical tools.

`Copyright (c) 2026 Asdale Dynamics, LLC`

## License

MIT. See LICENSE.
