"""Sensors that show today's progress in Home Assistant."""

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    runtime = hass.data[DOMAIN][entry.entry_id]
    created: set[str] = set()

    async def sync_children():
        fresh = []
        for child_id in runtime.child_ids():
            if child_id in created:
                continue
            created.add(child_id)
            fresh.append(ChildProgressSensor(runtime, entry.entry_id, child_id))
        if fresh:
            async_add_entities(fresh)

    runtime.set_entity_sync(sync_children)
    await sync_children()


class ChildProgressSensor(SensorEntity):
    """How many of today's tasks a child has finished."""

    _attr_should_poll = False
    _attr_icon = "mdi:check-circle-outline"
    _attr_has_entity_name = False

    def __init__(self, runtime, entry_id: str, child_id: str) -> None:
        self.runtime = runtime
        self._child_id = child_id
        self._attr_unique_id = f"{DOMAIN}_{child_id}_progress"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry_id)}, name="Kindertag")

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self.runtime.add_listener(self._handle_update))
        self._handle_update()

    def _handle_update(self) -> None:
        payload = self.runtime.sensor_payload(self._child_id)
        if payload is None:
            self._attr_available = False
        else:
            self._attr_available = True
            self._attr_name = f"{payload['name']} Aufgaben"
            self._attr_native_value = payload["state"]
            self._attr_extra_state_attributes = payload["attributes"]
        if self.hass is not None:
            self.async_write_ha_state()
