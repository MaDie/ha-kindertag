"""Pure Kindertag state: children, tasks, completions, grants, devices."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

DEFAULT_TASKS = (
    ("Aufstehen", "sunrise.fill", "morning"),
    ("Anziehen", "tshirt.fill", "morning"),
    ("Zähne putzen", "sparkles", "morning"),
    ("Frühstücken", "fork.knife", "morning"),
    ("Hausaufgaben", "book.fill", "afternoon"),
    ("Draußen spielen", "figure.walk", "afternoon"),
    ("Abendessen", "fork.knife", "evening"),
    ("Zähne putzen", "sparkles", "evening"),
    ("Pyjama anziehen", "bed.double.fill", "evening"),
    ("Vorlesen", "book.closed.fill", "evening"),
)

PERIODS = {"morning", "afternoon", "evening"}
ALLOWED_DOMAINS = {"light", "switch", "fan", "input_boolean", "media_player"}
HISTORY_DAYS = 120
SNAPSHOT_DAYS = 14


class LogicError(Exception):
    def __init__(self, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status = status


def empty_data() -> dict:
    return {
        "children": [],
        "tasks": [],
        "completions": [],
        "rules": [],
        "grants": [],
        "room_entities": [],
        "devices": [],
        "pairing_codes": [],
        "pair_failures": [],
    }


def new_id() -> str:
    return uuid.uuid4().hex


def local_now(now: datetime, tz: ZoneInfo) -> datetime:
    if now.tzinfo is None:
        return now.replace(tzinfo=tz)
    return now.astimezone(tz)


def day_string(now: datetime, tz: ZoneInfo) -> str:
    return local_now(now, tz).date().isoformat()


def iso(now: datetime, tz: ZoneInfo) -> str:
    return local_now(now, tz).isoformat(timespec="seconds")


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _require_text(value: str, label: str, limit: int) -> str:
    text = " ".join(value.split())
    if not text or len(text) > limit:
        raise LogicError(f"{label} muss 1 bis {limit} Zeichen haben.")
    return text


def _child(data: dict, child_id: str) -> dict:
    for child in data["children"]:
        if child["id"] == child_id:
            return child
    raise LogicError("Kind nicht gefunden.", 404)


def _task(data: dict, task_id: str) -> dict:
    for task in data["tasks"]:
        if task["id"] == task_id:
            return task
    raise LogicError("Aufgabe nicht gefunden.", 404)


def _prune(data: dict, today: str) -> None:
    cutoff = (datetime.fromisoformat(today) - timedelta(days=HISTORY_DAYS)).date().isoformat()
    data["completions"] = [item for item in data["completions"] if item["day"] >= cutoff]
    data["grants"] = [item for item in data["grants"] if item["day"] >= cutoff]


def create_child(data: dict, name: str, now: datetime, tz: ZoneInfo) -> str:
    child_id = new_id()
    data["children"].append({"id": child_id, "name": _require_text(name, "Name", 30)})
    for index, (title, symbol, period) in enumerate(DEFAULT_TASKS):
        data["tasks"].append(
            {
                "id": new_id(),
                "child_id": child_id,
                "title": title,
                "symbol": symbol,
                "period": period,
                "sort_index": index,
            }
        )
    _prune(data, day_string(now, tz))
    return child_id


def rename_child(data: dict, child_id: str, name: str) -> None:
    _child(data, child_id)["name"] = _require_text(name, "Name", 30)


def delete_child(data: dict, child_id: str) -> None:
    _child(data, child_id)
    data["children"] = [child for child in data["children"] if child["id"] != child_id]
    for key in ("tasks", "completions", "rules", "grants", "room_entities", "devices", "pairing_codes"):
        data[key] = [item for item in data[key] if item.get("child_id") != child_id]


def add_task(data: dict, child_id: str, title: str, symbol: str, period: str) -> str:
    _child(data, child_id)
    if period not in PERIODS:
        raise LogicError("Tageszeit ist ungültig.")
    symbol = _require_symbol(symbol)
    existing = [task["sort_index"] for task in data["tasks"] if task["child_id"] == child_id]
    task_id = new_id()
    data["tasks"].append(
        {
            "id": task_id,
            "child_id": child_id,
            "title": _require_text(title, "Aufgabe", 40),
            "symbol": symbol,
            "period": period,
            "sort_index": (max(existing) + 1) if existing else 0,
        }
    )
    return task_id


def update_task(data: dict, task_id: str, title: str, symbol: str, period: str) -> None:
    task = _task(data, task_id)
    if period not in PERIODS:
        raise LogicError("Tageszeit ist ungültig.")
    task["title"] = _require_text(title, "Aufgabe", 40)
    task["symbol"] = _require_symbol(symbol)
    task["period"] = period


def delete_task(data: dict, task_id: str) -> None:
    task = _task(data, task_id)
    data["tasks"] = [item for item in data["tasks"] if item["id"] != task_id]
    data["completions"] = [item for item in data["completions"] if item["task_id"] != task_id]
    for rule in data["rules"]:
        if rule["child_id"] == task["child_id"]:
            rule["task_ids"] = [item for item in rule["task_ids"] if item != task_id]


def set_completion(
    data: dict,
    task_id: str,
    completed: bool,
    now: datetime,
    tz: ZoneInfo,
    restrict_child_id: str | None = None,
) -> None:
    task = _task(data, task_id)
    if restrict_child_id and task["child_id"] != restrict_child_id:
        raise LogicError("Diese Aufgabe gehört zu einem anderen Kind.", 403)
    today = day_string(now, tz)
    data["completions"] = [
        item
        for item in data["completions"]
        if not (item["task_id"] == task_id and item["day"] == today)
    ]
    if completed:
        data["completions"].append(
            {
                "id": new_id(),
                "task_id": task_id,
                "child_id": task["child_id"],
                "day": today,
                "completed_at": iso(now, tz),
            }
        )
    _award_grants(data, task["child_id"], now, tz)
    _prune(data, today)


def add_rule(data: dict, child_id: str, name: str, minutes: int, task_ids: list[str]) -> str:
    _child(data, child_id)
    if not isinstance(minutes, int) or minutes < 1 or minutes > 180:
        raise LogicError("Die Freischaltung muss zwischen 1 und 180 Minuten liegen.")
    known = {task["id"] for task in data["tasks"] if task["child_id"] == child_id}
    chosen = []
    for task_id in task_ids:
        if task_id not in known:
            raise LogicError("Eine Aufgabe der Regel gehört nicht zu diesem Kind.")
        if task_id not in chosen:
            chosen.append(task_id)
    if not chosen:
        raise LogicError("Die Regel braucht mindestens eine Aufgabe.")
    rule_id = new_id()
    data["rules"].append(
        {
            "id": rule_id,
            "child_id": child_id,
            "name": _require_text(name, "Name der Belohnung", 40),
            "minutes": minutes,
            "task_ids": chosen,
        }
    )
    return rule_id


def delete_rule(data: dict, rule_id: str) -> None:
    if not any(rule["id"] == rule_id for rule in data["rules"]):
        raise LogicError("Regel nicht gefunden.", 404)
    data["rules"] = [rule for rule in data["rules"] if rule["id"] != rule_id]


def set_room_entities(data: dict, child_id: str, entities: list[dict]) -> None:
    _child(data, child_id)
    if len(entities) > 40:
        raise LogicError("Höchstens 40 Geräte pro Kind.")
    cleaned = []
    seen = set()
    for entity in entities:
        entity_id = str(entity.get("entity_id", "")).strip()
        domain, _, object_id = entity_id.partition(".")
        if domain not in ALLOWED_DOMAINS or not object_id.replace("_", "").isalnum():
            raise LogicError(f"{entity_id} kann nicht ein- und ausgeschaltet werden.")
        if entity_id in seen:
            continue
        seen.add(entity_id)
        name = str(entity.get("name") or entity_id).strip() or entity_id
        cleaned.append({"child_id": child_id, "entity_id": entity_id, "name": name[:60]})
    data["room_entities"] = [
        item for item in data["room_entities"] if item["child_id"] != child_id
    ] + cleaned


def entity_allowed(data: dict, child_id: str, entity_id: str) -> bool:
    return any(
        item["child_id"] == child_id and item["entity_id"] == entity_id for item in data["room_entities"]
    )


def create_pairing_code(data: dict, child_id: str, device_name: str, now: datetime, tz: ZoneInfo) -> str:
    _child(data, child_id)
    code = f"{secrets.randbelow(100_000_000):08d}"
    expires = local_now(now, tz) + timedelta(minutes=10)
    data["pairing_codes"] = [item for item in data["pairing_codes"] if item["child_id"] != child_id]
    data["pairing_codes"].append(
        {
            "code_hash": _token_hash(code),
            "child_id": child_id,
            "device_name": _require_text(device_name, "Gerätename", 40),
            "expires_at": expires.isoformat(timespec="seconds"),
        }
    )
    return code


def pair_device(data: dict, code: str, now: datetime, tz: ZoneInfo) -> tuple[str, dict]:
    moment = local_now(now, tz)
    recent = [
        item
        for item in data["pair_failures"]
        if datetime.fromisoformat(item) >= moment - timedelta(minutes=5)
    ]
    data["pair_failures"] = [item.isoformat(timespec="seconds") if isinstance(item, datetime) else item for item in recent]
    if len(data["pair_failures"]) >= 8:
        raise LogicError("Zu viele Versuche. Warte eine Minute und versuche es erneut.", 429)
    digest = _token_hash(code.strip())
    match = None
    remaining = []
    for item in data["pairing_codes"]:
        expires = datetime.fromisoformat(item["expires_at"])
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=tz)
        if expires < moment:
            continue
        if hmac.compare_digest(item["code_hash"], digest):
            match = item
            continue
        remaining.append(item)
    if match is None:
        data["pairing_codes"] = remaining
        data["pair_failures"].append(moment.isoformat(timespec="seconds"))
        raise LogicError("Der Code ist ungültig oder abgelaufen.", 401)
    data["pairing_codes"] = remaining
    data["pair_failures"] = []
    token = secrets.token_urlsafe(32)
    device = {
        "id": new_id(),
        "child_id": match["child_id"],
        "name": match["device_name"],
        "token_hash": _token_hash(token),
        "created_at": iso(now, tz),
    }
    data["devices"].append(device)
    return token, device


def delete_device(data: dict, device_id: str) -> None:
    if not any(device["id"] == device_id for device in data["devices"]):
        raise LogicError("Gerät nicht gefunden.", 404)
    data["devices"] = [device for device in data["devices"] if device["id"] != device_id]


def device_for_token(data: dict, token: str) -> dict | None:
    digest = _token_hash(token)
    for device in data["devices"]:
        if hmac.compare_digest(device["token_hash"], digest):
            return device
    return None


def parent_snapshot(data: dict, now: datetime, tz: ZoneInfo, states: dict | None = None) -> dict:
    return _snapshot(data, now, tz, states or {}, child_id=None)


def device_snapshot(data: dict, child_id: str, now: datetime, tz: ZoneInfo, states: dict | None = None) -> dict:
    return _snapshot(data, now, tz, states or {}, child_id=child_id)


def sensor_state(data: dict, child_id: str, now: datetime, tz: ZoneInfo) -> dict | None:
    child = next((item for item in data["children"] if item["id"] == child_id), None)
    if child is None:
        return None
    today = day_string(now, tz)
    tasks = [task for task in data["tasks"] if task["child_id"] == child_id]
    done = {
        item["task_id"]: item["completed_at"]
        for item in data["completions"]
        if item["child_id"] == child_id and item["day"] == today
    }
    active = _active_grant_text(data, child_id, now, tz)
    return {
        "name": child["name"],
        "state": f"{len(done)}/{len(tasks)}",
        "attributes": {
            "erledigt": [
                {"aufgabe": task["title"], "um": done[task["id"]]} for task in tasks if task["id"] in done
            ],
            "offen": [task["title"] for task in tasks if task["id"] not in done],
            "bildschirmzeit": active,
            "serie": streak_for(data, child_id, today),
        },
    }


def streak_for(data: dict, child_id: str, today: str) -> int:
    task_ids = {task["id"] for task in data["tasks"] if task["child_id"] == child_id}
    if not task_ids:
        return 0
    by_day: dict[str, set[str]] = {}
    for item in data["completions"]:
        if item["child_id"] == child_id and item["task_id"] in task_ids:
            by_day.setdefault(item["day"], set()).add(item["task_id"])
    cursor = datetime.fromisoformat(today).date()
    if not task_ids.issubset(by_day.get(cursor.isoformat(), set())):
        cursor -= timedelta(days=1)
    count = 0
    while task_ids.issubset(by_day.get(cursor.isoformat(), set())):
        count += 1
        cursor -= timedelta(days=1)
    return count


def _award_grants(data: dict, child_id: str, now: datetime, tz: ZoneInfo) -> None:
    today = day_string(now, tz)
    done = {
        item["task_id"]
        for item in data["completions"]
        if item["child_id"] == child_id and item["day"] == today
    }
    granted = {item["rule_id"] for item in data["grants"] if item["child_id"] == child_id and item["day"] == today}
    start = local_now(now, tz)
    for rule in data["rules"]:
        if rule["child_id"] != child_id or rule["id"] in granted or not rule["task_ids"]:
            continue
        if not set(rule["task_ids"]).issubset(done):
            continue
        end = start + timedelta(minutes=rule["minutes"])
        data["grants"].append(
            {
                "id": new_id(),
                "rule_id": rule["id"],
                "child_id": child_id,
                "name": rule["name"],
                "minutes": rule["minutes"],
                "day": today,
                "started_at": start.isoformat(timespec="seconds"),
                "ends_at": end.isoformat(timespec="seconds"),
                "task_ids": list(rule["task_ids"]),
            }
        )


def _snapshot(data: dict, now: datetime, tz: ZoneInfo, states: dict, child_id: str | None) -> dict:
    today = day_string(now, tz)
    earliest = (datetime.fromisoformat(today) - timedelta(days=SNAPSHOT_DAYS)).date().isoformat()
    children = data["children"] if child_id is None else [child for child in data["children"] if child["id"] == child_id]

    def keep(item: dict) -> bool:
        return child_id is None or item.get("child_id") == child_id

    tasks = sorted((task for task in data["tasks"] if keep(task)), key=lambda task: task["sort_index"])
    titles = {task["id"]: task["title"] for task in data["tasks"]}
    completions = []
    for item in sorted(data["completions"], key=lambda entry: entry["completed_at"], reverse=True):
        if keep(item) and item["day"] >= earliest:
            completions.append({**item, "task_title": titles.get(item["task_id"], "Aufgabe")})
    grants = []
    for item in sorted(data["grants"], key=lambda entry: entry["started_at"], reverse=True):
        if keep(item) and item["day"] >= earliest:
            grants.append({**item, "task_titles": [titles.get(task_id, "Aufgabe") for task_id in item["task_ids"]]})
    rooms = []
    for item in data["room_entities"]:
        if not keep(item):
            continue
        live = states.get(item["entity_id"], {})
        rooms.append(
            {
                "child_id": item["child_id"],
                "entity_id": item["entity_id"],
                "name": live.get("name") or item["name"],
                "state": live.get("state", "unavailable"),
            }
        )
    streaks = {child["id"]: streak_for(data, child["id"], today) for child in children}
    devices = [
        {"id": device["id"], "child_id": device["child_id"], "name": device["name"], "created_at": device["created_at"]}
        for device in data["devices"]
        if keep(device)
    ]
    return {
        "today": today,
        "timezone": str(tz),
        "children": children,
        "tasks": tasks,
        "completions": completions,
        "rules": [rule for rule in data["rules"] if keep(rule)],
        "grants": grants,
        "room_entities": rooms,
        "devices": devices,
        "streaks": streaks,
    }


def _active_grant_text(data: dict, child_id: str, now: datetime, tz: ZoneInfo) -> str | None:
    moment = local_now(now, tz)
    active = []
    for grant in data["grants"]:
        if grant["child_id"] != child_id:
            continue
        end = datetime.fromisoformat(grant["ends_at"])
        if end.tzinfo is None:
            end = end.replace(tzinfo=tz)
        if end > moment:
            active.append((end, grant))
    if not active:
        return None
    end, grant = max(active, key=lambda item: item[0])
    return f"{grant['name']} bis {end.strftime('%H:%M')}"


def _require_symbol(symbol: str) -> str:
    text = symbol.strip()
    if not text or len(text) > 64 or not all(char.isalnum() or char == "." for char in text):
        raise LogicError("Das Bild ist ungültig.")
    return text
