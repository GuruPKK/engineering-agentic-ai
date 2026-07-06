"""Command-line entry point for Chapter 1."""

from __future__ import annotations

import argparse
import sys

from trip_agent.model import LocalModelClient, ModelResponseError, ModelTransportError
from trip_agent.modes import DEFAULT_REQUEST, answer_only, bounded_agent, fixed_workflow


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Chapter 1 trip assistant — answer, workflow, or bounded agent."
    )
    parser.add_argument(
        "--mode",
        choices=["answer", "workflow", "agent"],
        required=True,
        help="Which machine to run",
    )
    parser.add_argument(
        "--request",
        default=DEFAULT_REQUEST,
        help="Travel request text",
    )
    parser.add_argument(
        "--max-turns",
        type=int,
        default=8,
        help="Maximum agent loop turns (agent mode only)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    client = LocalModelClient()

    try:
        if args.mode == "answer":
            result = answer_only(args.request, client)
        elif args.mode == "workflow":
            result = fixed_workflow(args.request, client)
        else:
            result = bounded_agent(args.request, client, max_turns=args.max_turns)
    except ModelTransportError as exc:
        print(f"Transport error: {exc}", file=sys.stderr)
        return 2
    except ModelResponseError as exc:
        print(f"Model response error: {exc}", file=sys.stderr)
        return 3

    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
