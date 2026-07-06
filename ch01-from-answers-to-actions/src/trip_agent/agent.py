"""Bounded agent loop: goal, choice, action, feedback."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from trip_agent.model import LocalModelClient, ModelResponseError
from trip_agent.tools import check_calendar, search_flights


class ActionName(str, Enum):
    ASK_CLARIFICATION = "ask_clarification"
    CHECK_CALENDAR = "check_calendar"
    SEARCH_FLIGHTS = "search_flights"
    FINALIZE = "finalize"


class Decision(BaseModel):
    action: ActionName
    reason: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    final_answer: str | None = None


class AgentState(BaseModel):
    request: str
    observations: list[str] = Field(default_factory=list)
    clarification_answer: str | None = None


DECISION_SYSTEM = """You are a bounded travel assistant runtime planner.

Choose exactly one next action from the allowed set:
- ask_clarification: ask the user one focused question when required details are missing
- check_calendar: inspect the calendar for a date label
- search_flights: search mock flights for a destination and meeting deadline
- finalize: stop and return a recommendation to the user

Rules:
- Use only the allowed actions.
- Do not claim anything was booked.
- Prefer checking the calendar before searching flights when the date matters.
- When finalizing, provide final_answer with a concise recommendation.
- Put action parameters in arguments:
  - ask_clarification: {"question": "..."}
  - check_calendar: {"date_label": "next Tuesday"}
  - search_flights: {"destination": "Chicago", "meeting_deadline": "2:00 PM"}
  - finalize: {"final_answer": "..."} (also set top-level final_answer)
"""


def choose_next(client: LocalModelClient, state: AgentState) -> Decision:
    observation_block = "\n".join(f"- {item}" for item in state.observations)
    if not observation_block:
        observation_block = "- (none yet)"

    user = (
        f"User request:\n{state.request}\n\n"
        f"Observations so far:\n{observation_block}\n\n"
        "Return one structured decision for the next step."
    )
    return client.structured(system=DECISION_SYSTEM, user=user, schema=Decision)


def run_bounded_agent(
    request: str,
    client: LocalModelClient,
    *,
    max_turns: int = 8,
) -> str:
    state = AgentState(request=request)

    for _ in range(max_turns):
        decision = choose_next(client, state)

        if decision.action == ActionName.ASK_CLARIFICATION:
            question = str(decision.arguments.get("question", "Which date should I use?"))
            state.observations.append(f"Clarification needed: {question}")
            # Chapter 1 uses a deterministic placeholder answer so the loop can continue
            # without interactive input. Later chapters add real human-in-the-loop flows.
            state.clarification_answer = "Use next Tuesday and prioritize the Chicago customer meeting."
            state.observations.append(f"User clarification: {state.clarification_answer}")
            continue

        if decision.action == ActionName.CHECK_CALENDAR:
            date_label = str(decision.arguments.get("date_label", "next Tuesday"))
            result = check_calendar(date_label)
            state.observations.append(f"Calendar result: {result.summary}")
            continue

        if decision.action == ActionName.SEARCH_FLIGHTS:
            destination = str(decision.arguments.get("destination", "Chicago"))
            meeting_deadline = str(decision.arguments.get("meeting_deadline", "2:00 PM"))
            result = search_flights(destination, meeting_deadline)
            state.observations.append(f"Flight search result: {result.summary}")
            continue

        if decision.action == ActionName.FINALIZE:
            answer = decision.final_answer or decision.arguments.get("final_answer")
            if not answer:
                raise ModelResponseError("Finalize action requires final_answer.")
            return str(answer)

        raise ModelResponseError(f"Unsupported action: {decision.action}")

    return "Stopped safely: maximum turns reached."
