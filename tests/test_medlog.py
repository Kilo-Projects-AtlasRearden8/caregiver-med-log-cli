"""Tests for MedLog models, storage, and CLI."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime

from medlog.models import Appointment, DoseLog, Medication, parse_date, parse_dose, parse_time
from medlog.storage import Storage

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_medlog(storage: str, *args):
    return subprocess.run(
        [sys.executable, "-m", "medlog", "--storage", storage, *args],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    )


class TestMedication(unittest.TestCase):
    def test_valid_medication(self):
        med = Medication("Lisinopril", "10 mg", ["08:00", "20:00"])
        self.assertEqual(med.validate(), [])

    def test_invalid_dose(self):
        med = Medication("X", "lots", ["08:00"])
        self.assertTrue(any("dose" in error.lower() for error in med.validate()))

    def test_missing_name(self):
        med = Medication("", "10 mg", ["08:00"])
        self.assertTrue(any("name" in error.lower() for error in med.validate()))

    def test_invalid_time(self):
        med = Medication("X", "10 mg", ["25:00"])
        self.assertTrue(any("time" in error.lower() for error in med.validate()))

    def test_next_dose_today(self):
        med = Medication("X", "10 mg", ["08:00", "20:00"])
        nxt = med.next_dose(datetime(2027, 1, 1, 7, 0))
        self.assertEqual(nxt, datetime(2027, 1, 1, 8, 0))

    def test_next_dose_rolls_to_next_day(self):
        med = Medication("X", "10 mg", ["08:00", "20:00"])
        nxt = med.next_dose(datetime(2027, 1, 1, 21, 0))
        self.assertEqual(nxt, datetime(2027, 1, 2, 8, 0))

    def test_next_dose_exact_time(self):
        med = Medication("X", "10 mg", ["08:00"])
        nxt = med.next_dose(datetime(2027, 1, 1, 8, 0))
        self.assertEqual(nxt, datetime(2027, 1, 1, 8, 0))


class TestDateLogic(unittest.TestCase):
    def test_days_until(self):
        appt = Appointment("Cardiology", date(2027, 1, 15))
        self.assertEqual(appt.days_until(date(2027, 1, 10)), 5)

    def test_appointment_is_overdue(self):
        appt = Appointment("Cardiology", date(2027, 1, 10))
        self.assertTrue(appt.is_overdue(date(2027, 1, 15)))
        self.assertFalse(appt.is_overdue(date(2027, 1, 5)))

    def test_appointment_today_not_overdue(self):
        appt = Appointment("Cardiology", date(2027, 1, 10))
        self.assertFalse(appt.is_overdue(date(2027, 1, 10)))
        self.assertEqual(appt.days_until(date(2027, 1, 10)), 0)


class TestParsers(unittest.TestCase):
    def test_parse_time(self):
        self.assertEqual(parse_time("08:00").hour, 8)
        self.assertEqual(parse_time("8:00").hour, 8)
        with self.assertRaises(ValueError):
            parse_time("25:00")
        with self.assertRaises(ValueError):
            parse_time("not-a-time")

    def test_parse_date(self):
        self.assertEqual(parse_date("2027-01-15"), date(2027, 1, 15))
        with self.assertRaises(ValueError):
            parse_date("not-a-date")

    def test_parse_dose(self):
        self.assertEqual(parse_dose("10 mg"), "10 mg")
        self.assertEqual(parse_dose("0.5 mcg"), "0.5 mcg")
        with self.assertRaises(ValueError):
            parse_dose("lots")


class TestStorage(unittest.TestCase):
    def setUp(self):
        _, self.path = tempfile.mkstemp(suffix=".json")
        os.close(_)

    def tearDown(self):
        os.unlink(self.path)

    def test_save_and_load_roundtrip(self):
        storage = Storage(self.path)
        storage.medications.append(Medication("Lisinopril", "10 mg", ["08:00"]))
        storage.appointments.append(Appointment("Cardiology", date(2027, 1, 15), "10:30", "Dr. Patel"))
        storage.doses.append(DoseLog("Lisinopril", datetime(2027, 1, 10, 8, 0), taken=True))
        storage.save()

        loaded = Storage(self.path)
        loaded.load()
        self.assertEqual(len(loaded.medications), 1)
        self.assertEqual(loaded.medications[0].name, "Lisinopril")
        self.assertEqual(len(loaded.appointments), 1)
        self.assertEqual(loaded.appointments[0].date, date(2027, 1, 15))
        self.assertEqual(loaded.appointments[0].time, "10:30")
        self.assertEqual(len(loaded.doses), 1)
        self.assertEqual(loaded.doses[0].medication, "Lisinopril")
        self.assertTrue(loaded.doses[0].taken)

    def test_missing_file_loads_empty(self):
        storage = Storage("/nonexistent/path/medlog.json")
        storage.load()
        self.assertEqual(storage.medications, [])
        self.assertEqual(storage.doses, [])
        self.assertEqual(storage.appointments, [])


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.storage = os.path.join(self.tmpdir, "medlog.json")

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def test_add_med_then_list(self):
        result = run_medlog(self.storage, "add-med", "Lisinopril", "10 mg", "08:00,20:00")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Lisinopril", result.stdout)

        result = run_medlog(self.storage, "list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Lisinopril", result.stdout)
        self.assertIn("10 mg", result.stdout)

    def test_add_appt_then_upcoming(self):
        result = run_medlog(
            self.storage, "add-appt", "Cardiology", "2027-01-15", "--time", "10:30", "--notes", "Dr. Patel"
        )
        self.assertEqual(result.returncode, 0, result.stderr)

        result = run_medlog(self.storage, "upcoming")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Cardiology", result.stdout)

    def test_export_csv_creates_file(self):
        run_medlog(self.storage, "add-med", "Lisinopril", "10 mg", "08:00")
        run_medlog(self.storage, "log-dose", "Lisinopril")
        result = run_medlog(self.storage, "export-csv", os.path.join(self.tmpdir, "out.csv"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.tmpdir, "out.csv")))
        with open(os.path.join(self.tmpdir, "out.csv"), encoding="utf-8") as handle:
            header = handle.readline()
        self.assertIn("medication", header)
        self.assertIn("dose", header)

    def test_invalid_med_fails(self):
        result = run_medlog(self.storage, "add-med", "", "not a dose", "25:00")
        self.assertNotEqual(result.returncode, 0)

    def test_version(self):
        result = run_medlog(self.storage, "--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("medlog 1.0.0", result.stdout)


if __name__ == "__main__":
    unittest.main()
