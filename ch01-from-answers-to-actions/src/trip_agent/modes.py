"""Three machines for the same trip request: answer, workflow, agent."""

from __future__ import annotations

from trip_agent.agent import run_bounded_agent
from trip_agent.model import LocalModelClient
from trip_agent.tools import check_calendar, search_flights

DEFAULT_REQUEST = (
    "Arrange my trip to Chicago next Tuesday. "
    "Keep the total cost below $1,500, avoid early-morning flights, "
    "check my calendar, and ask me before booking."
)


def answer_only(request: str, client: LocalModelClient) -> str:
    return client.text(
        system=(
            "Give travel advice only. "
            "Do not claim that you checked or changed external systems."
        ),
        user=request,
    )


def fixed_workflow(request: str, client: LocalModelClient) -> str:
    calendar = check_calendar("next Tuesday")
    flights = search_flights("Chicago", "1:00 PM")
    return client.text(
        system="Summarize the supplied tool results. Do not claim anything was booked.",
        user=(
            f"Request: {request}\n"
            f"Calendar: {calendar.summary}\n"
            f"Flights: {flights.summary}"
        ),
    )


def bounded_agent(request: str, client: LocalModelClient, *, max_turns: int = 8) -> str:
    return run_bounded_agent(request, client, max_turns=max_turns)
