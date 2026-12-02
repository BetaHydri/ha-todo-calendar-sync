"""Pure planning logic, free of Home Assistant imports so it is easy to test."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import re

DATE_ONLY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLOT_FORMAT = "%Y-%m-%dT%H:%M"


@dataclass(frozen=True)
class Item:
    """An open to-do item with its optional due day and time."""

    summary: str
    due_day: str | None = None  # 'YYYY-MM-DD'
    due_time: str | None = None  # 'HH:MM', only for due values with a time
    uid: str | None = None


@dataclass(frozen=True)
class Plan:
    """What to change in the calendar so it matches the to-do list."""

    delete: tuple[str, ...] = ()
    # (uid, day, summary, description) of an event that needs new content.
    update: tuple[tuple[str, str, str, str], ...] = ()
    # (day, summary, description) of an event to create.
    create: tuple[tuple[str, str, str], ...] = ()


def parse_due(
    value: object, to_local: Callable[[datetime], datetime] = lambda moment: moment
) -> tuple[str | None, str | None]:
    """Return the due day and time as strings, the time is None for dates.

    Values with a time zone go through to_local, values without one count as
    local time.
    """
    if value is None or value == "":
        return None, None
    if isinstance(value, datetime):
        moment = value
    elif isinstance(value, date):
        return value.isoformat(), None
    else:
        text = str(value).strip()
        if DATE_ONLY.match(text):
            return text, None
        try:
            moment = datetime.fromisoformat(text)
        except ValueError:
            return None, None
    if moment.tzinfo is not None:
        moment = to_local(moment)
    return moment.date().isoformat(), moment.strftime("%H:%M")


def build_pattern(title: str) -> re.Pattern[str]:
    """Match exactly the summaries the integration creates: '<title> (<n>)'."""
    return re.compile(rf"^{re.escape(title)} \(\d+\)$")


def make_summary(title: str, count: int) -> str:
    return f"{title} ({count})"


def make_description(lines: list[str], show_items: bool) -> str:
    if not show_items:
        return ""
    return "\n".join(f"- {line}" for line in lines)


def day_lines(
    items: list[Item],
    today: str,
    use_due: bool,
    overdue_label: str,
    carry_overdue: bool = True,
) -> dict[str, list[str]]:
    """Group the items by the day whose event shows them.

    Items without a due day belong to today. Overdue items belong to today as
    well, unless carry_overdue is off, then they stay on their due day. Overdue
    items come first, then items with a time by time, then the rest in list
    order.
    """
    groups: dict[str, list[tuple[int, str, int, str]]] = defaultdict(list)
    for index, item in enumerate(items):
        due = item.due_day if use_due else None
        if due is None:
            entry = (today, 2, "", item.summary)
        elif due < today and carry_overdue:
            since = f"{due} {item.due_time}" if item.due_time else due
            line = f"{item.summary} ({overdue_label} {since})"
            entry = (today, 0, f"{due} {item.due_time or ''}", line)
        elif item.due_time:
            entry = (due, 1, item.due_time, f"{item.due_time} {item.summary}")
        else:
            entry = (due, 2, "", item.summary)
        day, rank, key, line = entry
        groups[day].append((rank, key, index, line))
    return {
        day: [line for _rank, _key, _index, line in sorted(entries)]
        for day, entries in groups.items()
    }


def plan_changes(
    events: list[dict],
    title: str,
    items: list[Item],
    today: str,
    keep_past: bool,
    show_items: bool,
    use_due: bool = True,
    overdue_label: str = "overdue since",
    carry_overdue: bool = True,
) -> Plan:
    """Compare the calendar with the open items and return the changes.

    Each event is a dict with the keys uid, summary, start_day ('YYYY-MM-DD')
    and description. Only events named exactly '<title> (<n>)' are touched.
    Every day that has items gets one event, an existing one is updated in
    place. A managed event on a day without items is deleted, except events of
    past days when keep_past is set.
    """
    pattern = build_pattern(title)
    existing_by_day: dict[str, list[dict]] = defaultdict(list)
    for event in events:
        if event.get("uid") and pattern.match(str(event.get("summary", ""))):
            existing_by_day[event["start_day"]].append(event)

    lines = day_lines(items, today, use_due, overdue_label, carry_overdue)
    delete: list[str] = []
    update: list[tuple[str, str, str, str]] = []
    create: list[tuple[str, str, str]] = []
    for day in sorted(set(lines) | set(existing_by_day)):
        existing = existing_by_day.get(day, [])
        if day not in lines:
            if not (keep_past and day < today):
                delete += [event["uid"] for event in existing]
            continue
        summary = make_summary(title, len(lines[day]))
        description = make_description(lines[day], show_items)
        if not existing:
            create.append((day, summary, description))
            continue
        keep, *extra = existing
        delete += [event["uid"] for event in extra]
        unchanged = (
            keep["summary"] == summary
            and (keep.get("description") or "").strip() == description.strip()
        )
        if not unchanged:
            update.append((keep["uid"], day, summary, description))
    return Plan(tuple(delete), tuple(update), tuple(create))


@dataclass(frozen=True)
class TimedPlan:
    """What to change for the events of items with a due time."""

    delete: tuple[str, ...] = ()
    # (event uid, summary, start, end), start and end as 'YYYY-MM-DDTHH:MM'.
    update: tuple[tuple[str, str, str, str], ...] = ()
    # (item uid, summary, start, end)
    create: tuple[tuple[str, str, str, str], ...] = ()
    # Item uids whose event is no longer managed.
    forget: tuple[str, ...] = ()


def timed_slot(day: str, time: str, minutes: int) -> tuple[str, str]:
    """Return the start and the end of the event of a due time."""
    start = datetime.fromisoformat(f"{day}T{time}")
    return (
        start.strftime(SLOT_FORMAT),
        (start + timedelta(minutes=minutes)).strftime(SLOT_FORMAT),
    )


def plan_timed(
    mapping: dict[str, str],
    events: dict[str, dict],
    items: list[Item],
    today: str,
    keep_past: bool,
    minutes: int,
    enabled: bool,
    carry_overdue: bool = True,
) -> TimedPlan:
    """Plan the events at the due time of the items.

    The mapping links an item uid to the uid of its event and is the only way
    the events are found, so no other event is ever touched. The events dict
    holds the timed events of the calendar by uid with summary, start and end.
    An overdue item keeps its event only when carry_overdue is off, otherwise
    it appears in the all-day event of today alone.
    """
    desired: dict[str, tuple[str, str, str]] = {}
    if enabled:
        for item in items:
            current = item.due_day and (item.due_day >= today or not carry_overdue)
            if item.uid and current and item.due_time:
                start, end = timed_slot(item.due_day, item.due_time, minutes)
                desired[item.uid] = (item.summary, start, end)

    delete: list[str] = []
    update: list[tuple[str, str, str, str]] = []
    create: list[tuple[str, str, str, str]] = []
    forget: list[str] = []
    for item_uid, event_uid in mapping.items():
        event = events.get(event_uid)
        if item_uid in desired:
            summary, start, end = desired[item_uid]
            if event is None:
                # Deleted by hand, so it is created again.
                forget.append(item_uid)
            elif (event["summary"], event["start"], event["end"]) != (
                summary,
                start,
                end,
            ):
                update.append((event_uid, summary, start, end))
            continue
        past = event is None or event["start"][:10] < today
        if not (keep_past and past):
            delete.append(event_uid)
        forget.append(item_uid)
    for item_uid, (summary, start, end) in desired.items():
        if item_uid not in mapping or item_uid in forget:
            create.append((item_uid, summary, start, end))
    return TimedPlan(tuple(delete), tuple(update), tuple(create), tuple(forget))
