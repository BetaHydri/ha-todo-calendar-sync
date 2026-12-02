"""Constants for the To-do Local Calendar Sync integration."""
from __future__ import annotations

DOMAIN = "todo_local_calendar_sync"

CONF_TODO = "todo_entity"
CONF_CALENDAR = "calendar_entity"
CONF_TITLE = "title"
CONF_UPDATE_ON_CHANGE = "update_on_change"
CONF_DAILY_ROLLOVER = "daily_rollover"
CONF_DELETE_PAST = "delete_past_events"
CONF_SHOW_ITEMS = "show_items"
CONF_USE_DUE = "use_due_dates"
CONF_CARRY_OVERDUE = "carry_overdue"
CONF_TIMED_EVENTS = "timed_events"
CONF_EVENT_DURATION = "event_duration"
CONF_ROLLOVER_TIME = "rollover_time"
CONF_SETTLE_SECONDS = "settle_seconds"

DEFAULT_OPTIONS = {
    CONF_UPDATE_ON_CHANGE: True,
    CONF_DAILY_ROLLOVER: True,
    CONF_DELETE_PAST: True,
    CONF_SHOW_ITEMS: True,
    CONF_USE_DUE: True,
    CONF_CARRY_OVERDUE: True,
    CONF_TIMED_EVENTS: True,
    CONF_EVENT_DURATION: 30,
    CONF_ROLLOVER_TIME: "00:05:00",
    CONF_SETTLE_SECONDS: 60,
}

# How many days back the cleanup looks for old events of a list.
LOOKBACK_DAYS = 60
# How many days ahead it looks, later due days extend the window.
LOOKAHEAD_DAYS = 730

# Marker for open items whose due day has passed, by language.
OVERDUE_LABELS = {"en": "overdue since", "de": "überfällig seit"}

SERVICE_REBUILD = "rebuild"

STORAGE_VERSION = 1
