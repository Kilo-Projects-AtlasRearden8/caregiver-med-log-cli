"""Command line interface for MedLog."""
import argparse
import csv
import sys
from datetime import datetime
from typing import List, Optional

from .models import Appointment, DoseLog, Medication, parse_date
from .storage import Storage

DEFAULT_STORAGE = "medlog.json"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="medlog",
        description="Local-first medication and appointment tracker for caregivers.",
    )
    parser.add_argument("--storage", default=DEFAULT_STORAGE, help="path to JSON storage file")
    parser.add_argument("--version", action="version", version="medlog 1.0.0")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("add-med", help="add a medication")
    p.add_argument("name")
    p.add_argument("dose")
    p.add_argument('schedule', help='comma-separated times, e.g. "08:00,20:00"')

    p = sub.add_parser("log-dose", help="record a dose taken or skipped")
    p.add_argument("name")
    p.add_argument("--when", help="ISO timestamp, defaults to now")
    p.add_argument("--skipped", action="store_true")

    sub.add_parser("list", help="list medications, next doses, and appointments")

    p = sub.add_parser("add-appt", help="add an appointment")
    p.add_argument("title")
    p.add_argument("date", help="YYYY-MM-DD")
    p.add_argument("--time", help="HH:MM")
    p.add_argument("--notes", default="")

    sub.add_parser("upcoming", help="show upcoming appointments and next doses")

    p = sub.add_parser("export-csv", help="export all records to CSV")
    p.add_argument("path")

    return parser


def cmd_add_med(storage: Storage, args: argparse.Namespace) -> int:
    times = [t.strip() for t in args.schedule.split(",") if t.strip()]
    med = Medication(name=args.name.strip(), dose=args.dose.strip(), schedule=times)
    errors = med.validate()
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1
    storage.medications.append(med)
    storage.save()
    print(f"added medication '{med.name}' ({med.dose})")
    return 0


def cmd_log_dose(storage: Storage, args: argparse.Namespace) -> int:
    taken_at = datetime.fromisoformat(args.when) if args.when else datetime.now()
    dose = DoseLog(medication=args.name.strip(), taken_at=taken_at, skipped=args.skipped)
    storage.doses.append(dose)
    storage.save()
    status = "skipped" if dose.skipped else "taken"
    print(f"logged dose {status} for '{dose.medication}' at {taken_at.isoformat()}")
    return 0


def cmd_list(storage: Storage, args: argparse.Namespace) -> int:
    print("Medications:")
    if not storage.medications:
        print("  (none)")
    for med in storage.medications:
        nxt = med.next_dose()
        nxt_str = nxt.isoformat() if nxt else "n/a"
        print(f"  - {med.name}: {med.dose} at {', '.join(med.schedule)} -> next {nxt_str}")
    print("Appointments:")
    if not storage.appointments:
        print("  (none)")
    for appt in storage.appointments:
        when = appt.date.isoformat() + (f" {appt.time}" if appt.time else "")
        note = f"- {appt.notes}" if appt.notes else ""
        print(f"  - {appt.title}: {when} {note}")
    return 0


def cmd_add_appt(storage: Storage, args: argparse.Namespace) -> int:
    appt = Appointment(
        title=args.title.strip(),
        date=parse_date(args.date),
        time=args.time,
        notes=args.notes,
    )
    storage.appointments.append(appt)
    storage.save()
    print(f"added appointment '{appt.title}' on {appt.date.isoformat()}")
    return 0


def cmd_upcoming(storage: Storage, args: argparse.Namespace) -> int:
    now = datetime.now()
    today = now.date()
    print("Upcoming appointments:")
    upcoming = sorted(
        [a for a in storage.appointments if not a.is_overdue(today)],
        key=lambda a: a.date,
    )
    if not upcoming:
        print("  (none)")
    for appt in upcoming:
        print(f"  - {appt.date.isoformat()} {appt.time or ''} {appt.title} ({appt.days_until(today)} day(s))")
    print("Next doses:")
    for med in storage.medications:
        if not med.active:
            continue
        nxt = med.next_dose(now)
        print(f"  - {med.name}: {nxt.isoformat() if nxt else 'n/a'}")
    return 0


def cmd_export_csv(storage: Storage, args: argparse.Namespace) -> int:
    with open(args.path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["kind", "date", "time", "medication", "dose", "title", "notes", "taken", "skipped"])
        for med in storage.medications:
            writer.writerow(["medication", "", "", med.name, med.dose, "", "", "", ""])
        for dose in storage.doses:
            writer.writerow([
                "dose", dose.taken_at.date().isoformat(), dose.taken_at.time().isoformat(),
                dose.medication, "", "", dose.notes, dose.taken, dose.skipped,
            ])
        for appt in storage.appointments:
            writer.writerow(["appointment", appt.date.isoformat(), appt.time or "", "", "", appt.title, appt.notes, "", ""])
    print(f"exported to {args.path}")
    return 0


COMMANDS = {
    "add-med": cmd_add_med,
    "log-dose": cmd_log_dose,
    "list": cmd_list,
    "add-appt": cmd_add_appt,
    "upcoming": cmd_upcoming,
    "export-csv": cmd_export_csv,
}


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1
    storage = Storage(args.storage)
    storage.load()
    return COMMANDS[args.command](storage, args)
