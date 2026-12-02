"""Config flow and options flow for To-do Local Calendar Sync."""
from __future__ import annotations

from typing import Any

try:
    import probatio as vol
except ImportError:  # Home Assistant releases from before probatio
    import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
    CONF_CALENDAR,
    CONF_CARRY_OVERDUE,
    CONF_DAILY_ROLLOVER,
    CONF_DELETE_PAST,
    CONF_EVENT_DURATION,
    CONF_ROLLOVER_TIME,
    CONF_SETTLE_SECONDS,
    CONF_SHOW_ITEMS,
    CONF_TIMED_EVENTS,
    CONF_TITLE,
    CONF_TODO,
    CONF_UPDATE_ON_CHANGE,
    CONF_USE_DUE,
    DEFAULT_OPTIONS,
    DOMAIN,
)


def _title_taken(
    hass: HomeAssistant, calendar_id: str, title: str, ignore_entry_id: str | None
) -> bool:
    """Return whether another list already uses this title in the calendar.

    Two lists with the same title in one calendar would delete each other's
    events.
    """
    wanted = title.casefold()
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.entry_id == ignore_entry_id:
            continue
        config = {**entry.data, **entry.options}
        if (
            config.get(CONF_CALENDAR) == calendar_id
            and str(config.get(CONF_TITLE, "")).casefold() == wanted
        ):
            return True
    return False


class TodoCalendarSyncConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add one to-do list that is synced to one calendar."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            todo_id = user_input[CONF_TODO]
            calendar_id = user_input[CONF_CALENDAR]
            state = self.hass.states.get(todo_id)
            title = (user_input.get(CONF_TITLE) or "").strip() or (
                state.name if state else todo_id
            )
            await self.async_set_unique_id(f"{todo_id}|{calendar_id}")
            self._abort_if_unique_id_configured()
            if _title_taken(self.hass, calendar_id, title, None):
                errors["base"] = "title_in_use"
            else:
                return self.async_create_entry(
                    title=title,
                    data={
                        CONF_TODO: todo_id,
                        CONF_CALENDAR: calendar_id,
                        CONF_TITLE: title,
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_TODO): selector.EntitySelector(
                    {"filter": {"domain": "todo"}}
                ),
                vol.Required(CONF_CALENDAR): selector.EntitySelector(
                    {"filter": {"domain": "calendar", "integration": "local_calendar"}}
                ),
                vol.Optional(CONF_TITLE): selector.TextSelector(),
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return TodoCalendarSyncOptionsFlow()


class TodoCalendarSyncOptionsFlow(OptionsFlow):
    """Change the title and the behavior of one synced list."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self.config_entry
        current = {**DEFAULT_OPTIONS, **entry.data, **entry.options}
        errors: dict[str, str] = {}
        if user_input is not None:
            title = (user_input.get(CONF_TITLE) or "").strip() or current[CONF_TITLE]
            if _title_taken(self.hass, current[CONF_CALENDAR], title, entry.entry_id):
                errors["base"] = "title_in_use"
            else:
                user_input[CONF_TITLE] = title
                user_input[CONF_SETTLE_SECONDS] = int(user_input[CONF_SETTLE_SECONDS])
                user_input[CONF_EVENT_DURATION] = int(user_input[CONF_EVENT_DURATION])
                self.hass.config_entries.async_update_entry(entry, title=title)
                return self.async_create_entry(data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_TITLE): selector.TextSelector(),
                vol.Required(CONF_UPDATE_ON_CHANGE): selector.BooleanSelector(),
                vol.Required(CONF_DAILY_ROLLOVER): selector.BooleanSelector(),
                vol.Required(CONF_DELETE_PAST): selector.BooleanSelector(),
                vol.Required(CONF_SHOW_ITEMS): selector.BooleanSelector(),
                vol.Required(CONF_USE_DUE): selector.BooleanSelector(),
                vol.Required(CONF_CARRY_OVERDUE): selector.BooleanSelector(),
                vol.Required(CONF_TIMED_EVENTS): selector.BooleanSelector(),
                vol.Required(CONF_EVENT_DURATION): selector.NumberSelector(
                    {
                        "min": 5,
                        "max": 480,
                        "step": 5,
                        "unit_of_measurement": "min",
                        "mode": "box",
                    }
                ),
                vol.Required(CONF_ROLLOVER_TIME): selector.TimeSelector(),
                vol.Required(CONF_SETTLE_SECONDS): selector.NumberSelector(
                    {
                        "min": 5,
                        "max": 600,
                        "step": 5,
                        "unit_of_measurement": "s",
                        "mode": "box",
                    }
                ),
            }
        )
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or current
            ),
            errors=errors,
        )
