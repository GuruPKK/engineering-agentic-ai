"""Deterministic mock tools for Chapter 1.

Real calendar and booking integrations introduce authentication, write safety,
and privacy concerns reserved for later chapters. These mocks isolate the
question: who chooses the next step?
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CalendarResult:
    date_label: str
    events: tuple[str, ...]

    @property
    def summary(self) -> str:
        if not self.events:
            return f"No events on {self.date_label}."
        joined = "; ".join(self.events)
        return f"{self.date_label}: {joined}"


@dataclass(frozen=True)
class FlightOption:
    airline: str
    departure: str
    arrival: str
    price_usd: int

    def line(self) -> str:
        return (
            f"{self.airline} departs {self.departure}, arrives {self.arrival}, "
            f"${self.price_usd}"
        )


@dataclass(frozen=True)
class FlightSearchResult:
    destination: str
    meeting_deadline: str
    options: tuple[FlightOption, ...]

    @property
    def summary(self) -> str:
        if not self.options:
            return (
                f"No flights to {self.destination} found before {self.meeting_deadline}."
            )
        lines = [opt.line() for opt in self.options]
        header = f"Flights to {self.destination} arriving before {self.meeting_deadline}:"
        return header + " " + " | ".join(lines)


# Fixed mock calendar: two meetings on "next Tuesday" to surface ambiguity.
_CALENDAR: dict[str, tuple[str, ...]] = {
    "next tuesday": (
        "Customer meeting in Chicago at 2:00 PM",
        "Team sync (video) at 4:00 PM",
    ),
    "tuesday": (
        "Customer meeting in Chicago at 2:00 PM",
        "Team sync (video) at 4:00 PM",
    ),
}

# Mock flights: Chicago options under budget; Denver is more expensive.
_FLIGHTS: dict[str, tuple[FlightOption, ...]] = {
    "chicago": (
        FlightOption("Midway Air", "9:30 AM", "11:45 AM", 420),
        FlightOption("Lakefront Express", "11:00 AM", "1:10 PM", 510),
        FlightOption("RedEye Regional", "6:15 PM", "8:30 PM", 380),
    ),
    "denver": (
        FlightOption("Mountain Hopper", "7:00 AM", "10:30 AM", 890),
        FlightOption("Front Range", "1:00 PM", "4:15 PM", 760),
    ),
}


def check_calendar(date_label: str) -> CalendarResult:
    """Return mock calendar events for a date label."""
    key = date_label.strip().lower()
    events = _CALENDAR.get(key, ())
    return CalendarResult(date_label=date_label, events=events)


def search_flights(destination: str, meeting_deadline: str) -> FlightSearchResult:
    """Return mock flight options for a destination."""
    key = destination.strip().lower()
    options = _FLIGHTS.get(key, ())
    return FlightSearchResult(
        destination=destination,
        meeting_deadline=meeting_deadline,
        options=options,
    )
