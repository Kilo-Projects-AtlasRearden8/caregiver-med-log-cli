"""Core data models for MedLog."""
import re
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import List, Optional

TIME_RE = re.compile(r"^(\d{1,2}):(\d{2})$")
DOSE_RE = re.compile(r"^\d+(\.\d+)?\s*(mg|g|mcg|ml|unit|units)$", re.IGNORECASE)


def parse_time(value: str) -> time:
    match = TIME_RE.match(value.strip())
    if not match:
        raise ValueError(f"invalid time '{value}' (expected HH:MM)")
    hour = int(match.group(1))
    minute = int(match.group(2))
    if hour > 23 or minute > 59:
        raise ValueError(f"invalid time '{value}'")
    return time(hour, minute)


def parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError(f"invalid date '{value}' (expected YYYY-MM-DD)") from exc


def parse_dose(value: str) -> str:
    text = value.strip()
    if not DOSE_RE.match(text):
        raise ValueError(f"invalid dose '{value}' (expected like 10 mg)")
    return text


@dataclass
class Medication:
    name: str
    dose: str
    schedule: List[str]
    active: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def validate(self) -> List[str]:
        errors: List[str] = []
        if not self.name or not self.name.strip():
            errors.append("medication name is required")
        try:
            parse_dose(self.dose)
        except ValueError:
            errors.append(f"invalid dose '{self.dose}' (expected like 10 mg)")
        for item in self.schedule:
            try:
                parse_time(item)
            except ValueError:
                errors.append(f"invalid schedule time '{item}' (expected HH:MM)")
        return errors

    def schedule_times(self) -> List[time]:
        return sorted(parse_time(item) for item in self.schedule)

    def next_dose(self, after: Optional[datetime] = None) -> Optional[datetime]:
        if not self.schedule:
            return None
        ref = after or datetime.now()
        times = self.schedule_times()
        candidates = [
            datetime.combine(ref.date(), t)
            for t in times
            if datetime.combine(ref.date(), t) >= ref
        ]
        if candidates:
            return min(candidates)
        return datetime.combine(ref.date() + timedelta(days=1), times[0])


@dataclass
class DoseLog:
    medication: str
    taken_at: datetime
    taken: bool = True
    skipped: bool = False
    notes: str = ""


@dataclass
class Appointment:
    title: str
    date: date
    time: Optional[str] = None
    notes: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def days_until(self, today: Optional[date] = None) -> int:
        return (self.date - (today or date.today())).days

    def is_overdue(self, today: Optional[date] = None) -> bool:
        return self.days_until(today) < 0
