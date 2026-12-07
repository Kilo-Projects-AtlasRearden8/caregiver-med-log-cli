"""JSON storage for MedLog records."""
import json
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from typing import List

from .models import Appointment, DoseLog, Medication, parse_date


class Storage:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.medications: List[Medication] = []
        self.doses: List[DoseLog] = []
        self.appointments: List[Appointment] = []

    def load(self) -> None:
        if not self.path.exists():
            return
        with open(self.path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        self.medications = [
            Medication(**item) for item in data.get("medications", [])
        ]
        self.doses = [
            DoseLog(
                medication=item["medication"],
                taken_at=datetime.fromisoformat(item["taken_at"]),
                taken=item.get("taken", True),
                skipped=item.get("skipped", False),
                notes=item.get("notes", ""),
            )
            for item in data.get("doses", [])
        ]
        self.appointments = [
            Appointment(
                title=item["title"],
                date=parse_date(item["date"]),
                time=item.get("time"),
                notes=item.get("notes", ""),
                created_at=item.get("created_at", ""),
            )
            for item in data.get("appointments", [])
        ]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "medications": [asdict(m) for m in self.medications],
            "doses": [self._dose_to_dict(d) for d in self.doses],
            "appointments": [self._appt_to_dict(a) for a in self.appointments],
        }
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    @staticmethod
    def _dose_to_dict(dose: DoseLog) -> dict:
        data = asdict(dose)
        data["taken_at"] = dose.taken_at.isoformat()
        return data

    @staticmethod
    def _appt_to_dict(appt: Appointment) -> dict:
        data = asdict(appt)
        data["date"] = appt.date.isoformat()
        return data
