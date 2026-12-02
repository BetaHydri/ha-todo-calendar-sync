"""To-do Local Calendar Sync: show open to-do items as all-day events."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, SERVICE_REBUILD
from .manager import TodoCalendarSync

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type TodoCalendarSyncConfigEntry = ConfigEntry[TodoCalendarSync]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the service that rebuilds all events on demand."""

    async def async_rebuild(call: ServiceCall) -> None:
        for entry in hass.config_entries.async_loaded_entries(DOMAIN):
            await entry.runtime_data.async_rebuild()

    hass.services.async_register(DOMAIN, SERVICE_REBUILD, async_rebuild)
    return True


async def async_setup_entry(
    hass: HomeAssistant, entry: TodoCalendarSyncConfigEntry
) -> bool:
    """Set up one to-do list to calendar sync."""
    entry.runtime_data = TodoCalendarSync(hass, entry)
    entry.runtime_data.async_start()
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: TodoCalendarSyncConfigEntry
) -> bool:
    """Unload the entry, the listeners are removed by the entry itself."""
    return True


async def _async_reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Apply changed options by reloading the entry."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Forget which events belong to the removed list, the events stay."""
    await TodoCalendarSync.async_remove_storage(hass, entry)
