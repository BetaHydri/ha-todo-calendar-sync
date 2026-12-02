"""Unit tests for the pure planning logic of the integration."""
import importlib.util
import pathlib
import sys
import unittest

LOGIC = (
    pathlib.Path(__file__).resolve().parents[1]
    / "custom_components"
    / "todo_local_calendar_sync"
    / "logic.py"
)
spec = importlib.util.spec_from_file_location("todo_sync_logic", LOGIC)
logic = importlib.util.module_from_spec(spec)
# dataclasses resolves string annotations through sys.modules.
sys.modules[spec.name] = logic
spec.loader.exec_module(logic)

TODAY = "2026-12-02"


def event(summary, day, uid="u", description=""):
    return {
        "uid": uid,
        "summary": summary,
        "start_day": day,
        "description": description,
    }


def plan(events, items, **kwargs):
    options = {"keep_past": False, "show_items": True, **kwargs}
    return logic.plan_changes(events, "Shopping list", items, TODAY, **options)


class BuildPatternTests(unittest.TestCase):
    def test_matches_only_generated_summaries(self):
        pattern = logic.build_pattern("Shopping list")
        self.assertTrue(pattern.match("Shopping list (1)"))
        self.assertTrue(pattern.match("Shopping list (12)"))
        self.assertFalse(pattern.match("Shopping list"))
        self.assertFalse(pattern.match("Shopping list Christmas"))
        self.assertFalse(pattern.match("My Shopping list (1)"))
        self.assertFalse(pattern.match("Shopping list (x)"))

    def test_title_is_escaped(self):
        pattern = logic.build_pattern("To-do (home)")
        self.assertTrue(pattern.match("To-do (home) (3)"))
        self.assertFalse(pattern.match("To-do home (3)"))


class TextTests(unittest.TestCase):
    def test_summary_has_the_count(self):
        self.assertEqual(logic.make_summary("Shopping list", 3), "Shopping list (3)")

    def test_description_lists_the_items(self):
        self.assertEqual(logic.make_description(["Milk", "Bread"], True), "- Milk\n- Bread")

    def test_description_is_empty_when_hidden(self):
        self.assertEqual(logic.make_description(["Milk"], False), "")


class CreateTests(unittest.TestCase):
    def test_creates_the_event_when_none_exists(self):
        self.assertEqual(
            plan([], ["Milk", "Bread"]),
            logic.Plan(create=("Shopping list (2)", "- Milk\n- Bread")),
        )

    def test_nothing_to_do_for_an_empty_list_without_events(self):
        self.assertEqual(plan([], []), logic.Plan())

    def test_hidden_items_give_an_empty_description(self):
        result = plan([], ["Milk"], show_items=False)
        self.assertEqual(result.create, ("Shopping list (1)", ""))


class DeleteTests(unittest.TestCase):
    def test_empty_list_removes_todays_event(self):
        events = [event("Shopping list (2)", TODAY, "today")]
        self.assertEqual(plan(events, []).delete, ("today",))

    def test_past_events_are_deleted(self):
        events = [event("Shopping list (6)", "2026-12-01", "past")]
        result = plan(events, ["Milk"])
        self.assertEqual(result.delete, ("past",))
        self.assertIsNotNone(result.create)

    def test_keep_past_keeps_earlier_days(self):
        events = [event("Shopping list (6)", "2026-12-01", "past")]
        result = plan(events, ["Milk"], keep_past=True)
        self.assertEqual(result.delete, ())
        self.assertIsNotNone(result.create)

    def test_keep_past_still_replaces_today(self):
        events = [
            event("Shopping list (6)", "2026-12-01", "past"),
            event("Shopping list (2)", TODAY, "today"),
        ]
        result = plan(events, [], keep_past=True)
        self.assertEqual(result.delete, ("today",))

    def test_events_of_later_days_are_never_touched(self):
        events = [event("Shopping list (3)", "2026-12-03", "future")]
        result = plan(events, [])
        self.assertEqual(result.delete, ())

    def test_duplicates_of_today_are_removed(self):
        events = [
            event("Shopping list (1)", TODAY, "first", "- Milk"),
            event("Shopping list (1)", TODAY, "second", "- Milk"),
        ]
        result = plan(events, ["Milk"])
        self.assertEqual(result.delete, ("second",))
        self.assertIsNone(result.update)
        self.assertIsNone(result.create)


class UpdateTests(unittest.TestCase):
    def test_unchanged_event_is_left_alone(self):
        events = [event("Shopping list (1)", TODAY, "today", "- Milk")]
        self.assertEqual(plan(events, ["Milk"]), logic.Plan())

    def test_changed_items_update_the_event_in_place(self):
        events = [event("Shopping list (1)", TODAY, "today", "- Milk")]
        result = plan(events, ["Milk", "Bread"])
        self.assertEqual(
            result.update, ("today", "Shopping list (2)", "- Milk\n- Bread")
        )
        self.assertIsNone(result.create)
        self.assertEqual(result.delete, ())

    def test_missing_description_counts_as_empty(self):
        events = [event("Shopping list (1)", TODAY, "today", None)]
        self.assertEqual(plan(events, ["Milk"], show_items=False), logic.Plan())


class OtherEventsTests(unittest.TestCase):
    def test_manual_events_are_ignored(self):
        events = [event("Shopping list Christmas", "2026-12-01", "manual")]
        self.assertEqual(plan(events, []), logic.Plan())

    def test_events_of_other_lists_are_ignored(self):
        events = [
            event("Packing list (2)", TODAY, "other"),
            event("Shopping (1)", TODAY, "prefix"),
            event("Shopping list (1)", TODAY, "own", "- Milk"),
        ]
        result = plan(events, [])
        self.assertEqual(result.delete, ("own",))

    def test_events_without_uid_are_ignored(self):
        events = [event("Shopping list (2)", "2026-12-01", None)]
        self.assertEqual(plan(events, []), logic.Plan())


if __name__ == "__main__":
    unittest.main()
