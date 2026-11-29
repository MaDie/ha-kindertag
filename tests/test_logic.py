import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "kindertag"))
import logic

TZ = ZoneInfo("Europe/Berlin")
NOW = datetime(2026, 11, 29, 7, 41, tzinfo=TZ)


class KindertagLogicTest(unittest.TestCase):
    def setUp(self):
        self.data = logic.empty_data()
        self.child_id = logic.create_child(self.data, "Emma", NOW, TZ)

    def test_new_child_gets_default_tasks(self):
        tasks = [task for task in self.data["tasks"] if task["child_id"] == self.child_id]
        self.assertEqual(len(tasks), len(logic.DEFAULT_TASKS))
        self.assertEqual(logic.streak_for(self.data, self.child_id, "2026-11-29"), 0)

    def test_completing_rule_grants_screen_time_once(self):
        task_ids = [task["id"] for task in self.data["tasks"][:2]]
        logic.add_rule(self.data, self.child_id, "Spielen", 30, task_ids)
        logic.set_completion(self.data, task_ids[0], True, NOW, TZ)
        self.assertEqual(len(self.data["grants"]), 0)
        logic.set_completion(self.data, task_ids[1], True, NOW, TZ)
        self.assertEqual(len(self.data["grants"]), 1)
        grant = self.data["grants"][0]
        self.assertEqual(grant["name"], "Spielen")
        self.assertEqual(grant["ends_at"], "2026-11-29T08:11:00+01:00")
        logic.set_completion(self.data, task_ids[1], False, NOW, TZ)
        logic.set_completion(self.data, task_ids[1], True, NOW + timedelta(minutes=5), TZ)
        self.assertEqual(len(self.data["grants"]), 1)

    def test_streak_counts_finished_days(self):
        tasks = [task for task in self.data["tasks"] if task["child_id"] == self.child_id]
        yesterday = NOW - timedelta(days=1)
        for task in tasks:
            logic.set_completion(self.data, task["id"], True, yesterday, TZ)
        self.assertEqual(logic.streak_for(self.data, self.child_id, "2026-11-29"), 1)
        for task in tasks:
            logic.set_completion(self.data, task["id"], True, NOW, TZ)
        self.assertEqual(logic.streak_for(self.data, self.child_id, "2026-11-29"), 2)

    def test_pairing_code_is_single_use_and_hides_token(self):
        code = logic.create_pairing_code(self.data, self.child_id, "Emmas iPad", NOW, TZ)
        token, device = logic.pair_device(self.data, code, NOW, TZ)
        self.assertNotIn(token, str(device))
        found = logic.device_for_token(self.data, token)
        self.assertEqual(found["child_id"], self.child_id)
        with self.assertRaises(logic.LogicError):
            logic.pair_device(self.data, code, NOW, TZ)
        snapshot = logic.device_snapshot(self.data, self.child_id, NOW, TZ)
        self.assertNotIn("token_hash", str(snapshot))
        other = logic.create_child(self.data, "Noah", NOW, TZ)
        self.assertTrue(all(task["child_id"] == self.child_id for task in snapshot["tasks"]))
        self.assertNotEqual(other, self.child_id)

    def test_room_entity_must_be_switchable(self):
        logic.set_room_entities(
            self.data,
            self.child_id,
            [{"entity_id": "light.emma_decke", "name": "Decke"}],
        )
        self.assertTrue(logic.entity_allowed(self.data, self.child_id, "light.emma_decke"))
        with self.assertRaises(logic.LogicError):
            logic.set_room_entities(self.data, self.child_id, [{"entity_id": "lock.haustuer", "name": "Tür"}])


if __name__ == "__main__":
    unittest.main()
