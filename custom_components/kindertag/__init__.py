"""Kindertag integration."""

from __future__ import annotations

import logging
from pathlib import Path

import voluptuous as vol
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, PLATFORMS
from .http_api import register_views
from .runtime import KindertagRuntime

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    runtime = KindertagRuntime(hass)
    await runtime.async_load()
    hass.data[DOMAIN][entry.entry_id] = runtime
    register_views(hass)
    await _register_panel(hass)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    async def complete_task(call):
        try:
            await runtime.async_set_completion(call.data["task_id"], call.data["completed"])
        except Exception as err:  # noqa: BLE001 - surface the message in the service response
            _LOGGER.error("Aufgabe konnte nicht gesetzt werden: %s", err)

    hass.services.async_register(
        DOMAIN,
        "complete_task",
        complete_task,
        schema=vol.Schema(
            {
                vol.Required("task_id"): cv.string,
                vol.Optional("completed", default=True): cv.boolean,
            }
        ),
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.services.async_remove(DOMAIN, "complete_task")
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    hass.data[DOMAIN].pop(entry.entry_id, None)
    try:
        from homeassistant.components import frontend

        frontend.async_remove_panel(hass, "kindertag")
    except Exception:  # noqa: BLE001 - panel may already be gone
        _LOGGER.debug("Kindertag-Panel war nicht registriert")
    return unloaded


async def _register_panel(hass: HomeAssistant) -> None:
    panel_dir = Path(__file__).parent / "panel"
    try:
        await hass.http.async_register_static_paths([StaticPathConfig("/kindertag_static", str(panel_dir), False)])
    except RuntimeError:
        _LOGGER.debug("Kindertag-Dateien sind bereits registriert")
    try:
        from homeassistant.components import panel_custom

        await panel_custom.async_register_panel(
            hass,
            frontend_url_path="kindertag",
            webcomponent_name="kindertag-panel",
            sidebar_title="Kindertag",
            sidebar_icon="mdi:human-child",
            js_url="/kindertag_static/panel.js?v=0.2.0",
            module_url="/kindertag_static/panel.js?v=0.2.0",
            require_admin=True,
        )
    except Exception:  # noqa: BLE001 - the app API still works without the sidebar
        _LOGGER.exception("Kindertag-Panel konnte nicht registriert werden")
