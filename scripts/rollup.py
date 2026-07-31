#!/usr/bin/env python3
"""Read registry/BOOT-COMPLIANCE.md and produce docs/data.json.

Emits: total inside/outside credits, per-day burn, defect concentration, and the
funding-defensible ratio outside-contract / platform-total when a platform baseline
is provided at scripts/platform_baseline.json.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
LEDGER = REPO / "registry" / "BOOT-COMPLIANCE.md"
DATA = REPO / "docs" / "data.json"
BASELINE = REPO / "scripts" / "platform_baseline.json"

ROW = re.compile(
    r"^\|\s*(?P<date>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\s*\|"
    r"\s*(?P<platform>[^|]+?)\s*\|"
    r"\s*(?P<session>[^|]+?)\s*\|"
    r"\s*(?P<turn>\d+)\s*\|"
    r"\s*(?P<model>[^|]*?)\s*\|"
    r"\s*(?P<tin>\d+)\s*\|"
    r"\s*(?P<tout>\d+)\s*\|"
    r"\s*(?P<credits>[\d.]+)\s*\|"
    r"\s*(?P<inside>true|false)\s*\|"
    r"\s*(?P<defect>[^|]*?)\s*\|"
    r"\s*(?P<reason>.+?)\s*\|\s*$"
)


def parse_rows() -> list[dict]:
    rows = []
    for line in LEDGER.read_text().splitlines():
        m = ROW.match(line)
        if not m:
            continue
        d = m.groupdict()
        d["tokens_in"] = int(d.pop("tin"))
        d["tokens_out"] = int(d.pop("tout"))
        d["credits"] = float(d["credits"])
        d["turn"] = int(d["turn"])
        d["inside"] = d["inside"] == "true"
        rows.append(d)
    return rows


def rollup(window_days: int) -> dict:
    rows = parse_rows()
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=window_days)
    rows = [r for r in rows if dt.datetime.strptime(r["date"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc) >= cutoff]

    inside = sum(r["credits"] for r in rows if r["inside"])
    outside = sum(r["credits"] for r in rows if not r["inside"])
    total = inside + outside

    by_day: dict[str, float] = collections.defaultdict(float)
    outside_by_day: dict[str, float] = collections.defaultdict(float)
    for r in rows:
        day = r["date"][:10]
        by_day[day] += r["credits"]
        if not r["inside"]:
            outside_by_day[day] += r["credits"]

    defects: dict[str, int] = collections.defaultdict(int)
    for r in rows:
        if not r["inside"]:
            cls = (r["defect"] or "").strip("— ")
            for token in re.split(r"[+ ]", cls):
                if token:
                    defects[token] += 1

    heavy = sorted(outside_by_day.values(), reverse=True)
    heaviest_day_ratio = None
    if outside_by_day:
        median = sorted(outside_by_day.values())[len(outside_by_day) // 2]
        heaviest_day_ratio = round(heavy[0] / median, 2) if median else None

    platform_total = None
    ratio = None
    if BASELINE.exists():
        b = json.loads(BASELINE.read_text())
        platform_total = b.get("credits_total")
        if platform_total:
            ratio = round(outside / platform_total, 4)

    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_days": window_days,
        "row_count": len(rows),
        "inside_credits": round(inside, 4),
        "outside_credits": round(outside, 4),
        "total_credits": round(total, 4),
        "outside_share_of_egd": round(outside / total, 4) if total else None,
        "platform_total_credits": platform_total,
        "outside_share_of_platform": ratio,
        "by_day": dict(sorted(by_day.items())),
        "outside_by_day": dict(sorted(outside_by_day.items())),
        "defects_by_class": dict(defects),
        "heaviest_outside_day_ratio_to_median": heaviest_day_ratio,
    }


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--window", default="30d")
    args = p.parse_args()
    days = int(args.window.rstrip("d"))
    data = rollup(days)
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, indent=2) + "\n")
    print(f"{days}-day outside-contract burn: {data['outside_credits']} credits "
          f"({round((data['outside_share_of_egd'] or 0) * 100, 2)}% of EgD total)")
    if data["outside_share_of_platform"] is not None:
        print(f"  = {round(data['outside_share_of_platform'] * 100, 2)}% of platform total")
    else:
        print("  platform baseline not present (scripts/platform_baseline.json); ratio unavailable")
    return 0


if __name__ == "__main__":
    sys.exit(main())
