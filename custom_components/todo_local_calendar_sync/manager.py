"""Keeps the all-day calendar events of one to-do list up to date."""
from __future__ import annotations

import asyncio
from datetime import date, datetime, time, timedelta
import logging
from typing import Any

from homeassistant.components import calendar
from homeassistant.components.calendar import (
    EVENT_DESCRIPTION,
    EVENT_END,
    EVENT_START,
    EVENT_SUMMARY,
    CalendarEntity,
    CalendarEntityFeature,
    CalendarEvent,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import (
    CALLBACK_TYPE,
    Event,
    EventStateChangedData,
    HomeAssistant,
    callback,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CALENDAR,
    CONF_DAILY_ROLLOVER,
    CONF_DELETE_PAST,
    CONF_ROLLOVER_TIME,
    CONF_SETTLE_SECONDS,
    CONF_SHOW_ITEMS,
    CONF_TITLE,
    CONF_TODO,
    CONF_UPDATE_ON_CHANGE,
    CONF_USE_DUE,
    DEFAULT_OPTIONS,
    LOOKAHEAD_DAYS,
    LOOKBACK_DAYS,
    OVERDUE_LABELS,
)
from .logic import Item, parse_due, plan_changes

_LOGGER = logging.getLogger(__name__)

INVALID_STATES = {STATE_UNAVAILABLE, STATE_UNKNOWN}
REQUIRED_FEATURES = (
    CalendarEntityFeature.CREATE_EVENT
    | CalendarEntityFeature.DELETE_EVENT
    | CalendarEntityFeature.UPDATE_EVENT
)


def _event_to_dict(event: CalendarEvent) -> dict[str, Any]:
    start = event.start
    day = dt_util.as_local(start).date() if isinstance(start, datetime) else start
    return {
        "uid": event.uid,
        "summary": event.summary,
        "start_day": day.isoformat(),
        "description": event.description,
    }


class TodoCalendarSync:
    """Mirror the open items of one to-do list into a calendar."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._lock = asyncio.Lock()
        self._cancel_settle: CALLBACK_TYPE | None = None

    @property
    def config(self) -> dict[str, Any]:
        return {**DEFAULT_OPTIONS, **self.entry.data, **self.entry.options}

    @callback
    def async_start(self) -> None:
        """Register the listeners, they are removed when the entry unloads."""
        config = self.config
        self.entry.async_on_unload(self._cancel_pending)
        self.entry.async_on_unload(
            async_track_state_change_event(
                self.hass, [config[CONF_TODO]], self._handle_todo_change
            )
        )
        if config[CONF_DAILY_ROLLOVER]:
            at = dt_util.parse_time(str(config[CONF_ROLLOVER_TIME])) or time(0, 5)
            self.entry.async_on_unload(
                async_track_time_change(
                    self.hass,
                    self._handle_rollover,
                    hour=at.hour,
                    minute=at.minute,
                    second=at.second,
                )
            )
        if cancel := async_at_started(self.hass, self._handle_started):
            self.entry.async_on_unload(cancel)

    @callback
    def _cancel_pending(self) -> None:
        if self._cancel_settle:
            self._cancel_settle()
            self._cancel_settle = None

    @callback
    def _handle_todo_change(self, event: Event[EventStateChangedData]) -> None:
        old, new = event.data["old_state"], event.data["new_state"]
        # The state is the number of open items. Ignore availability changes
        # and attribute-only updates.
        if old is None or new is None:
            return
        if old.state in INVALID_STATES or new.state in INVALID_STATES:
            return
        if old.state == new.state or not self.config[CONF_UPDATE_ON_CHANGE]:
            return
        # Every further change restarts the wait, so a burst causes one rebuild.
        self._cancel_pending()
        delay = float(self.config[CONF_SETTLE_SECONDS])
        _LOGGER.debug(
            "%s changed from %s to %s, rebuilding in %s s",
            self.config[CONF_TODO],
            old.state,
            new.state,
            delay,
        )
        self._cancel_settle = async_call_later(self.hass, delay, self._handle_settled)

    async def _handle_settled(self, _now: datetime) -> None:
        self._cancel_settle = None
        await self.async_rebuild()

    async def _handle_rollover(self, _now: datetime) -> None:
        await self.async_rebuild()

    async def _handle_started(self, _hass: HomeAssistant) -> None:
        await self.async_rebuild()

    def _calendar_entity(self) -> CalendarEntity | None:
        calendar_id = self.config[CONF_CALENDAR]
        component = self.hass.data.get(calendar.DATA_COMPONENT)
        entity = component.get_entity(calendar_id) if component else None
        if entity is None:
            _LOGGER.warning("Calendar %s is not available, skipping", calendar_id)
            return None
        if (entity.supported_features & REQUIRED_FEATURES) != REQUIRED_FEATURES:
            _LOGGER.warning(
                "Calendar %s cannot create, update and delete events", calendar_id
            )
            return None
        return entity

    async def _async_open_items(self) -> list[Item]:
        todo_id = self.config[CONF_TODO]
        response = await self.hass.services.async_call(
            "todo",
            "get_items",
            {"entity_id": todo_id, "status": "needs_action"},
            blocking=True,
            return_response=True,
        )
        items = []
        for raw in response[todo_id]["items"]:
            due_day, due_time = parse_due(raw.get("due"), dt_util.as_local)
            items.append(Item(str(raw["summary"]), due_day, due_time))
        return items

    async def async_rebuild(self) -> None:
        """Bring the calendar in line with the open items of the list."""
        async with self._lock:
            try:
                await self._async_rebuild()
            except HomeAssistantError as err:
                _LOGGER.error(
                    "Could not sync %s to %s: %s",
                    self.config[CONF_TODO],
                    self.config[CONF_CALENDAR],
                    err,
                )

    async def _async_rebuild(self) -> None:
        config = self.config
        state = self.hass.states.get(config[CONF_TODO])
        if state is None or state.state in INVALID_STATES:
            _LOGGER.debug("%s is not available, skipping", config[CONF_TODO])
            return
        entity = self._calendar_entity()
        if entity is None:
            return

        items = await self._async_open_items()
        today = dt_util.now().date()
        end = today + timedelta(days=LOOKAHEAD_DAYS)
        if config[CONF_USE_DUE]:
            # A due day beyond the usual window still has to be searched.
            due_days = [item.due_day for item in items if item.due_day]
            if due_days:
                end = max(end, date.fromisoformat(max(due_days)))
        events = await entity.async_get_events(
            self.hass,
            dt_util.start_of_local_day(today - timedelta(days=LOOKBACK_DAYS)),
            dt_util.start_of_local_day(end + timedelta(days=1)),
        )
        language = self.hass.config.language.split("-")[0]
        plan = plan_changes(
            [_event_to_dict(event) for event in events],
            config[CONF_TITLE],
            items,
            today.isoformat(),
            keep_past=not config[CONF_DELETE_PAST],
            show_items=config[CONF_SHOW_ITEMS],
            use_due=config[CONF_USE_DUE],
            overdue_label=OVERDUE_LABELS.get(language, OVERDUE_LABELS["en"]),
        )
        _LOGGER.debug("%s: %d open items, plan %s", config[CONF_TODO], len(items), plan)

        for uid in plan.delete:
            await entity.async_delete_event(uid)
        for uid, day, summary, description in plan.update:
            await entity.async_update_event(
                uid, self._event_data(date.fromisoformat(day), summary, description)
            )
        for day, summary, description in plan.create:
            data = self._event_data(date.fromisoformat(day), summary, description)
            if not description:
                del data[EVENT_DESCRIPTION]
            await entity.async_create_event(**data)

    @staticmethod
    def _event_data(day: date, summary: str, description: str) -> dict[str, Any]:
        return {
            EVENT_SUMMARY: summary,
            EVENT_START: day,
            EVENT_END: day + timedelta(days=1),
            EVENT_DESCRIPTION: description,
        }
