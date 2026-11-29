"""Home Assistant runtime around the Kindertag state."""

from __future__ import annotations

import copy
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import STORAGE_KEY, STORAGE_VERSION
from .logic import (
    LogicError,
    add_rule,
    add_task,
    create_child,
    create_pairing_code,
    delete_child,
    delete_device,
    delete_rule,
    delete_task,
    device_for_token,
    device_snapshot,
    empty_data,
    entity_allowed,
    parent_snapshot,
    pair_device,
    rename_child,
    sensor_state,
    set_completion,
    set_room_entities,
    update_task,
)

_LOGGER = logging.getLogger(__name__)


class KindertagRuntime:
    """Persists Kindertag data and talks to the Home Assistant state machine."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._data = empty_data()
        self._listeners: list = []
        self._entity_sync = None

    async def async_load(self) -> None:
        stored = await self._store.async_load()
        self._data = stored or empty_data()
        for key, value in empty_data().items():
            self._data.setdefault(key, value if not isinstance(value, list) else [])

    def add_listener(self, listener):
        self._listeners.append(listener)

        def remove():
            if listener in self._listeners:
                self._listeners.remove(listener)

        return remove

    def set_entity_sync(self, sync) -> None:
        self._entity_sync = sync

    def child_ids(self) -> list[str]:
        return [child["id"] for child in self._data["children"]]

    def sensor_payload(self, child_id: str) -> dict | None:
        return sensor_state(self._data, child_id, self._now(), self._zone())

    async def async_parent_snapshot(self) -> dict:
        data = copy.deepcopy(self._data)
        return parent_snapshot(data, self._now(), self._zone(), self._states(data))

    async def async_create_child(self, name: str) -> dict:
        def mutate(data):
            create_child(data, name, self._now(), self._zone())

        await self._mutate(mutate, f"Kind {name} angelegt")
        return await self.async_parent_snapshot()

    async def async_rename_child(self, child_id: str, name: str) -> dict:
        await self._mutate(lambda data: rename_child(data, child_id, name), f"Kind heißt jetzt {name}")
        return await self.async_parent_snapshot()

    async def async_delete_child(self, child_id: str) -> dict:
        await self._mutate(lambda data: delete_child(data, child_id), "Kind entfernt")
        return await self.async_parent_snapshot()

    async def async_add_task(self, child_id: str, title: str, symbol: str, period: str) -> dict:
        await self._mutate(
            lambda data: add_task(data, child_id, title, symbol, period),
            f"Aufgabe {title} angelegt",
        )
        return await self.async_parent_snapshot()

    async def async_update_task(self, task_id: str, title: str, symbol: str, period: str) -> dict:
        await self._mutate(
            lambda data: update_task(data, task_id, title, symbol, period),
            f"Aufgabe {title} geändert",
        )
        return await self.async_parent_snapshot()

    async def async_delete_task(self, task_id: str) -> dict:
        await self._mutate(lambda data: delete_task(data, task_id), "Aufgabe entfernt")
        return await self.async_parent_snapshot()

    async def async_set_completion(self, task_id: str, completed: bool, child_id: str | None = None) -> dict:
        titles = {task["id"]: task["title"] for task in self._data["tasks"]}

        def mutate(data):
            set_completion(data, task_id, completed, self._now(), self._zone(), child_id)

        title = titles.get(task_id, "Aufgabe")
        message = f"{title} erledigt" if completed else f"{title} wieder offen"
        await self._mutate(mutate, message)
        if child_id:
            return await self._device_snapshot_for_child(child_id)
        return await self.async_parent_snapshot()

    async def async_add_rule(self, child_id: str, name: str, minutes: int, task_ids: list[str]) -> dict:
        await self._mutate(
            lambda data: add_rule(data, child_id, name, int(minutes), task_ids),
            f"Belohnung {name} angelegt",
        )
        return await self.async_parent_snapshot()

    async def async_delete_rule(self, rule_id: str) -> dict:
        await self._mutate(lambda data: delete_rule(data, rule_id), "Belohnung entfernt")
        return await self.async_parent_snapshot()

    async def async_set_entities(self, child_id: str, entities: list[dict]) -> dict:
        await self._mutate(lambda data: set_room_entities(data, child_id, entities), "Zimmergeräte gespeichert")
        return await self.async_parent_snapshot()

    async def async_create_pairing_code(self, child_id: str, device_name: str) -> dict:
        code = None

        def mutate(data):
            nonlocal code
            code = create_pairing_code(data, child_id, device_name, self._now(), self._zone())

        await self._mutate(mutate, f"Kopplung für {device_name} erstellt", log=False)
        return {"code": code, "device_name": device_name, "child_id": child_id}

    async def async_pair(self, code: str) -> dict:
        token = None
        device = None

        def mutate(data):
            nonlocal token, device
            token, device = pair_device(data, code, self._now(), self._zone())

        await self._mutate(mutate, "Kindergerät gekoppelt", log=False)
        snapshot = await self._device_snapshot_for_child(device["child_id"])
        child = next(item for item in snapshot["children"] if item["id"] == device["child_id"])
        return {
            "token": token,
            "device_id": device["id"],
            "child_id": device["child_id"],
            "child_name": child["name"],
            "snapshot": snapshot,
        }

    async def async_delete_device(self, device_id: str) -> dict:
        await self._mutate(lambda data: delete_device(data, device_id), "Kindergerät entfernt")
        return await self.async_parent_snapshot()

    async def async_device_snapshot(self, token: str) -> dict:
        device = device_for_token(self._data, token)
        if device is None:
            raise LogicError("Gerät ist nicht gekoppelt.", 401)
        return await self._device_snapshot_for_child(device["child_id"])

    async def async_device_complete(self, token: str, task_id: str, completed: bool) -> dict:
        device = device_for_token(self._data, token)
        if device is None:
            raise LogicError("Gerät ist nicht gekoppelt.", 401)
        return await self.async_set_completion(task_id, completed, device["child_id"])

    async def async_turn(self, token: str, entity_id: str, turn_on: bool) -> dict:
        device = device_for_token(self._data, token)
        if device is None:
            raise LogicError("Gerät ist nicht gekoppelt.", 401)
        if not entity_allowed(self._data, device["child_id"], entity_id):
            raise LogicError("Dieses Gerät ist für das Kind nicht freigegeben.", 403)
        service = "turn_on" if turn_on else "turn_off"
        await self.hass.services.async_call(
            "homeassistant",
            service,
            {"entity_id": entity_id},
            blocking=True,
        )
        return await self._device_snapshot_for_child(device["child_id"])

    async def _device_snapshot_for_child(self, child_id: str) -> dict:
        data = copy.deepcopy(self._data)
        return device_snapshot(data, child_id, self._now(), self._zone(), self._states(data, child_id))

    async def _mutate(self, mutation, message: str, log: bool = True) -> None:
        trial = copy.deepcopy(self._data)
        mutation(trial)
        self._data = trial
        await self._store.async_save(self._data)
        if log:
            self._log(message)
        self._notify()

    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()
        if self._entity_sync:
            self.hass.async_create_task(self._entity_sync())

    def _log(self, message: str) -> None:
        self.hass.bus.async_fire(
            "logbook_entry",
            {
                "name": "Kindertag",
                "message": message,
                "domain": "kindertag",
                "entity_id": "sensor.kindertag",
            },
        )

    def _states(self, data: dict, child_id: str | None = None) -> dict:
        result = {}
        for item in data["room_entities"]:
            if child_id and item["child_id"] != child_id:
                continue
            state = self.hass.states.get(item["entity_id"])
            if state is None:
                continue
            result[item["entity_id"]] = {
                "state": state.state,
                "name": state.attributes.get("friendly_name", item["name"]),
            }
        return result

    def _now(self) -> datetime:
        return dt_util.now()

    def _zone(self) -> ZoneInfo:
        try:
            return ZoneInfo(self.hass.config.time_zone)
        except Exception:  # noqa: BLE001 - fall back if the configured zone cannot be loaded
            _LOGGER.warning("Zeitzone %s ist ungültig, nutze UTC", self.hass.config.time_zone)
            return ZoneInfo("UTC")
