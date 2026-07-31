#!/usr/bin/env python3
"""Append a single row to registry/BOOT-COMPLIANCE.md.

Vendor-neutral. Estimator uses characters / 4 unless a real token count is given.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
LEDGER = REPO / "registry" / "BOOT-COMPLIANCE.md"
RATES = REPO / "scripts" / "rates.json"


def credits_for(tokens_in: int, tokens_out: int) -> float:
    rate = json.loads(RATES.read_text())["credit_per_token"]
    return round((tokens_in + tokens_out) * rate, 4)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--platform", required=True)
    p.add_argument("--session", required=True)
    p.add_argument("--turn", type=int, required=True)
    p.add_argument("--model", default="")
    p.add_argument("--tokens-in", type=int, required=True)
    p.add_argument("--tokens-out", type=int, required=True)
    p.add_argument("--inside", choices=["true", "false"], required=True)
    p.add_argument("--defect", default="", help="R S I L C or blank")
    p.add_argument("--reason", required=True)
    args = p.parse_args()

    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    c = credits_for(args.tokens_in, args.tokens_out)
    row = (
        f"| {ts} | {args.platform} | {args.session} | {args.turn} | {args.model} | "
        f"{args.tokens_in} | {args.tokens_out} | {c} | {args.inside} | "
        f"{args.defect or '—'} | {args.reason} |\n"
    )
    with LEDGER.open("a") as f:
        f.write(row)
    print(f"logged: session={args.session} turn={args.turn} inside={args.inside} credits={c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
