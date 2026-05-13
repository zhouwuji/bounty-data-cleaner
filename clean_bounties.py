from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path


SKILL_CHOICES = ("frontend", "script", "data", "rust")


@dataclass
class Bounty:
    title: str
    project: str
    skills: str
    payout_usd: int
    deadline_days: int
    effort: int
    priority_score: int


def parse_money(text: str) -> int:
    match = re.search(r"(\d[\d,]*)", text or "")
    if not match:
        return 0
    return int(match.group(1).replace(",", ""))


def parse_int(text: str, default: int) -> int:
    try:
        return int(str(text).strip())
    except (TypeError, ValueError):
        return default


def normalize_skills(text: str) -> list[str]:
    raw = (text or "").lower()
    found = [skill for skill in SKILL_CHOICES if skill in raw]
    return found or ["general"]


def priority_score(
    payout_usd: int,
    deadline_days: int,
    effort: int,
    skills: list[str],
    preferred: set[str],
) -> int:
    score = 0
    score += min(payout_usd // 50, 10)
    score += max(0, 6 - min(deadline_days, 6))
    score += max(0, 6 - effort)
    if preferred.intersection(skills):
        score += 5
    return score


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def dedupe(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[tuple[str, str]] = set()
    clean: list[dict[str, str]] = []
    for row in rows:
        key = (
            (row.get("title") or "").strip().lower(),
            (row.get("project") or "").strip().lower(),
        )
        if key in seen:
            continue
        seen.add(key)
        clean.append(row)
    return clean


def transform(rows: list[dict[str, str]], preferred: set[str]) -> list[Bounty]:
    items: list[Bounty] = []
    for row in dedupe(rows):
        title = (row.get("title") or "").strip()
        project = (row.get("project") or "").strip()
        skills = normalize_skills(row.get("skills") or "")
        payout = parse_money(row.get("payout") or "")
        deadline_days = parse_int(row.get("deadline_days"), 7)
        effort = parse_int(row.get("effort"), 3)
        score = priority_score(payout, deadline_days, effort, skills, preferred)
        items.append(
            Bounty(
                title=title,
                project=project,
                skills=", ".join(skills),
                payout_usd=payout,
                deadline_days=deadline_days,
                effort=effort,
                priority_score=score,
            )
        )
    return sorted(
        items,
        key=lambda item: (-item.priority_score, item.deadline_days, -item.payout_usd),
    )


def write_rows(path: Path, items: list[Bounty]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "title",
                "project",
                "skills",
                "payout_usd",
                "deadline_days",
                "effort",
                "priority_score",
            ],
        )
        writer.writeheader()
        for item in items:
            writer.writerow(item.__dict__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Clean and rank bounty CSV exports."
    )
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("output_csv", type=Path)
    parser.add_argument(
        "--preferred",
        nargs="*",
        default=["frontend", "script", "data"],
        help="Preferred skill tags used to boost priority score.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    preferred = {skill.lower() for skill in args.preferred}
    rows = load_rows(args.input_csv)
    items = transform(rows, preferred)
    write_rows(args.output_csv, items)
    print(f"Processed {len(rows)} rows -> {len(items)} ranked tasks")


if __name__ == "__main__":
    main()
