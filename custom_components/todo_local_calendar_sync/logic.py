"""Pure planning logic, free of Home Assistant imports so it is easy to test."""
from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Plan:
    """What to change in the calendar so it matches the to-do list."""

    delete: tuple[str, ...] = ()
    # (uid, summary, description) of today's event that needs new content.
    update: tuple[str, str, str] | None = None
    # (summary, description) of the event to create for today.
    create: tuple[str, str] | None = None


def build_pattern(title: str) -> re.Pattern[str]:
    """Match exactly the summaries the integration creates: '<title> (<n>)'."""
    return re.compile(rf"^{re.escape(title)} \(\d+\)$")


def make_summary(title: str, count: int) -> str:
    return f"{title} ({count})"


def make_description(items: list[str], show_items: bool) -> str:
    if not show_items:
        return ""
    return "\n".join(f"- {item}" for item in items)


def plan_changes(
    events: list[dict],
    title: str,
    items: list[str],
    today: str,
    keep_past: bool,
    show_items: bool,
) -> Plan:
    """Compare the calendar with the open items and return the changes.

    Each event is a dict with the keys uid, summary, start_day ('YYYY-MM-DD')
    and description. Only events named exactly '<title> (<n>)' are touched.
    Past events are deleted unless keep_past is set, events of later days are
    never touched. An existing event of today is updated instead of replaced.
    """
    pattern = build_pattern(title)
    managed = [
        event
        for event in events
        if event.get("uid") and pattern.match(str(event.get("summary", "")))
    ]
    todays = [event for event in managed if event["start_day"] == today]
    delete = (
        []
        if keep_past
        else [event["uid"] for event in managed if event["start_day"] < today]
    )
    if not items:
        delete += [event["uid"] for event in todays]
        return Plan(delete=tuple(delete))

    summary = make_summary(title, len(items))
    description = make_description(items, show_items)
    if not todays:
        return Plan(delete=tuple(delete), create=(summary, description))

    keep, *extra = todays
    delete += [event["uid"] for event in extra]
    unchanged = (
        keep["summary"] == summary
        and (keep.get("description") or "").strip() == description.strip()
    )
    update = None if unchanged else (keep["uid"], summary, description)
    return Plan(delete=tuple(delete), update=update)
