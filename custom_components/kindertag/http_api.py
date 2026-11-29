"""HTTP API used by the Mein Tag app and the Kindertag panel."""

from __future__ import annotations

import logging

import voluptuous as vol
from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN
from .logic import LogicError

_LOGGER = logging.getLogger(__name__)

TASK_BODY = vol.Schema(
    {
        vol.Required("child_id"): cv.string,
        vol.Required("title"): cv.string,
        vol.Required("symbol"): cv.string,
        vol.Required("period"): vol.In(["morning", "afternoon", "evening"]),
    }
)
RULE_BODY = vol.Schema(
    {
        vol.Required("child_id"): cv.string,
        vol.Required("name"): cv.string,
        vol.Required("minutes"): vol.All(vol.Coerce(int), vol.Range(min=1, max=180)),
        vol.Required("task_ids"): [cv.string],
    }
)


def runtime_from(hass):
    for value in hass.data.get(DOMAIN, {}).values():
        if value.__class__.__name__ == "KindertagRuntime":
            return value
    return None


class KindertagAdminView(HomeAssistantView):
    """Parent routes. Home Assistant has already checked the access token."""

    requires_auth = True

    def _runtime(self, request):
        user = request["hass_user"]
        if user is None or not user.is_admin:
            return None, self.json({"error": "Nur Administratoren dürfen Kindertag verwalten."}, status_code=403)
        runtime = runtime_from(request.app["hass"])
        if runtime is None:
            return None, self.json({"error": "Kindertag ist nicht eingerichtet."}, status_code=503)
        return runtime, None

    async def _run(self, request, action):
        runtime, error = self._runtime(request)
        if error:
            return error
        try:
            return self.json(await action(runtime))
        except LogicError as err:
            return self.json({"error": err.message}, status_code=err.status)
        except vol.Invalid as err:
            return self.json({"error": str(err)}, status_code=400)
        except Exception:
            _LOGGER.exception("Kindertag-Anfrage fehlgeschlagen")
            return self.json({"error": "Die Anfrage konnte nicht ausgeführt werden."}, status_code=500)


class StateView(KindertagAdminView):
    url = "/api/kindertag/state"
    name = "api:kindertag:state"

    async def get(self, request):
        return await self._run(request, lambda runtime: runtime.async_parent_snapshot())


class ChildrenView(KindertagAdminView):
    url = "/api/kindertag/children"
    name = "api:kindertag:children"

    async def post(self, request):
        body = await request.json()
        name = body.get("name", "")
        return await self._run(request, lambda runtime: runtime.async_create_child(name))


class ChildView(KindertagAdminView):
    url = "/api/kindertag/children/{child_id}"
    name = "api:kindertag:child"

    async def patch(self, request, child_id):
        body = await request.json()
        name = body.get("name", "")
        return await self._run(request, lambda runtime: runtime.async_rename_child(child_id, name))

    async def delete(self, request, child_id):
        return await self._run(request, lambda runtime: runtime.async_delete_child(child_id))


class TasksView(KindertagAdminView):
    url = "/api/kindertag/tasks"
    name = "api:kindertag:tasks"

    async def post(self, request):
        async def action(runtime):
            body = TASK_BODY(await request.json())
            return await runtime.async_add_task(body["child_id"], body["title"], body["symbol"], body["period"])

        return await self._run(request, action)


class TaskView(KindertagAdminView):
    url = "/api/kindertag/tasks/{task_id}"
    name = "api:kindertag:task"

    async def patch(self, request, task_id):
        schema = vol.Schema(
            {vol.Required("title"): cv.string, vol.Required("symbol"): cv.string, vol.Required("period"): cv.string}
        )

        async def action(runtime):
            body = schema(await request.json())
            return await runtime.async_update_task(task_id, body["title"], body["symbol"], body["period"])

        return await self._run(request, action)

    async def delete(self, request, task_id):
        return await self._run(request, lambda runtime: runtime.async_delete_task(task_id))


class CompletionView(KindertagAdminView):
    url = "/api/kindertag/completions"
    name = "api:kindertag:completions"

    async def post(self, request):
        schema = vol.Schema({vol.Required("task_id"): cv.string, vol.Required("completed"): bool})

        async def action(runtime):
            body = schema(await request.json())
            return await runtime.async_set_completion(body["task_id"], body["completed"])

        return await self._run(request, action)


class RulesView(KindertagAdminView):
    url = "/api/kindertag/rules"
    name = "api:kindertag:rules"

    async def post(self, request):
        async def action(runtime):
            body = RULE_BODY(await request.json())
            return await runtime.async_add_rule(body["child_id"], body["name"], body["minutes"], body["task_ids"])

        return await self._run(request, action)


class RuleView(KindertagAdminView):
    url = "/api/kindertag/rules/{rule_id}"
    name = "api:kindertag:rule"

    async def delete(self, request, rule_id):
        return await self._run(request, lambda runtime: runtime.async_delete_rule(rule_id))


class EntitiesView(KindertagAdminView):
    url = "/api/kindertag/children/{child_id}/entities"
    name = "api:kindertag:entities"

    async def put(self, request, child_id):
        schema = vol.Schema({vol.Required("entities"): [dict]})

        async def action(runtime):
            body = schema(await request.json())
            return await runtime.async_set_entities(child_id, body["entities"])

        return await self._run(request, action)


class PairingView(KindertagAdminView):
    url = "/api/kindertag/pairing-codes"
    name = "api:kindertag:pairing"

    async def post(self, request):
        schema = vol.Schema({vol.Required("child_id"): cv.string, vol.Required("device_name"): cv.string})

        async def action(runtime):
            body = schema(await request.json())
            return await runtime.async_create_pairing_code(body["child_id"], body["device_name"])

        return await self._run(request, action)


class DeviceAdminView(KindertagAdminView):
    url = "/api/kindertag/devices/{device_id}"
    name = "api:kindertag:device-admin"

    async def delete(self, request, device_id):
        return await self._run(request, lambda runtime: runtime.async_delete_device(device_id))


class KindertagDeviceView(HomeAssistantView):
    """Child-device routes. They carry a device token, not a Home Assistant token."""

    requires_auth = False

    def _token(self, request) -> str:
        return request.headers.get("X-Kindertag-Token", "").strip()

    def _runtime(self, request):
        runtime = runtime_from(request.app["hass"])
        if runtime is None:
            return None, self.json({"error": "Kindertag ist nicht eingerichtet."}, status_code=503)
        if not self._token(request):
            return None, self.json({"error": "Gerät ist nicht gekoppelt."}, status_code=401)
        return runtime, None

    async def _run(self, request, action):
        runtime, error = self._runtime(request)
        if error:
            return error
        try:
            return self.json(await action(runtime, self._token(request)))
        except LogicError as err:
            return self.json({"error": err.message}, status_code=err.status)
        except vol.Invalid as err:
            return self.json({"error": str(err)}, status_code=400)
        except Exception:
            _LOGGER.exception("Kindertag-Geräteanfrage fehlgeschlagen")
            return self.json({"error": "Die Anfrage konnte nicht ausgeführt werden."}, status_code=500)


class PairView(HomeAssistantView):
    url = "/api/kindertag/pair"
    name = "api:kindertag:pair"
    requires_auth = False

    async def post(self, request):
        runtime = runtime_from(request.app["hass"])
        if runtime is None:
            return self.json({"error": "Kindertag ist nicht eingerichtet."}, status_code=503)
        try:
            body = vol.Schema({vol.Required("code"): cv.string})(await request.json())
            return self.json(await runtime.async_pair(body["code"]))
        except LogicError as err:
            return self.json({"error": err.message}, status_code=err.status)
        except vol.Invalid as err:
            return self.json({"error": str(err)}, status_code=400)


class DeviceStateView(KindertagDeviceView):
    url = "/api/kindertag/device/state"
    name = "api:kindertag:device-state"

    async def get(self, request):
        return await self._run(request, lambda runtime, token: runtime.async_device_snapshot(token))


class DeviceCompletionView(KindertagDeviceView):
    url = "/api/kindertag/device/completions"
    name = "api:kindertag:device-completions"

    async def post(self, request):
        schema = vol.Schema({vol.Required("task_id"): cv.string, vol.Required("completed"): bool})

        async def action(runtime, token):
            body = schema(await request.json())
            return await runtime.async_device_complete(token, body["task_id"], body["completed"])

        return await self._run(request, action)


class DeviceTurnView(KindertagDeviceView):
    url = "/api/kindertag/device/turn"
    name = "api:kindertag:device-turn"

    async def post(self, request):
        schema = vol.Schema({vol.Required("entity_id"): cv.string, vol.Required("on"): bool})

        async def action(runtime, token):
            body = schema(await request.json())
            return await runtime.async_turn(token, body["entity_id"], body["on"])

        return await self._run(request, action)


def register_views(hass) -> None:
    """Register each route once."""
    if hass.data.get(DOMAIN, {}).get("views_registered"):
        return
    views = (
        StateView,
        ChildrenView,
        ChildView,
        TasksView,
        TaskView,
        CompletionView,
        RulesView,
        RuleView,
        EntitiesView,
        PairingView,
        DeviceAdminView,
        PairView,
        DeviceStateView,
        DeviceCompletionView,
        DeviceTurnView,
    )
    for view in views:
        hass.http.register_view(view())
    hass.data[DOMAIN]["views_registered"] = True


# Imported for type checkers that look for an aiohttp response alias.
_ = web
