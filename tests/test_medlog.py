"""Tests for MedLog models and storage."""

import os
import tempfile
import unittest
from datetime import date, datetime

from medlog.models import Appointment, DoseLog, Medication, parse_date, parse_dose, parse_time
from medlog.storage import Storage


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


if __name__ == "__main__":
    unittest.main()
