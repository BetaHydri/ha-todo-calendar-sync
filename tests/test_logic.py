"""Unit tests for the pure planning logic of the integration."""
from datetime import date, datetime, timedelta, timezone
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
TOMORROW = "2026-12-03"
YESTERDAY = "2026-12-01"


def item(summary, due_day=None, due_time=None):
    return logic.Item(summary, due_day, due_time)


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


class ParseDueTests(unittest.TestCase):
    def test_nothing_is_no_due_value(self):
        self.assertEqual(logic.parse_due(None), (None, None))
        self.assertEqual(logic.parse_due(""), (None, None))

    def test_date_string_has_no_time(self):
        self.assertEqual(logic.parse_due("2026-12-05"), ("2026-12-05", None))

    def test_date_object_has_no_time(self):
        self.assertEqual(logic.parse_due(date(2026, 12, 5)), ("2026-12-05", None))

    def test_naive_datetime_counts_as_local(self):
        self.assertEqual(
            logic.parse_due("2026-12-05 20:30:00"), ("2026-12-05", "20:30")
        )
        self.assertEqual(
            logic.parse_due(datetime(2026, 12, 5, 8, 5)), ("2026-12-05", "08:05")
        )

    def test_aware_datetime_goes_through_to_local(self):
        plus_one = timezone(timedelta(hours=1))
        to_local = lambda moment: moment.astimezone(plus_one)  # noqa: E731
        self.assertEqual(
            logic.parse_due("2026-12-05T19:30:00+00:00", to_local),
            ("2026-12-05", "20:30"),
        )
        self.assertEqual(
            logic.parse_due("2026-12-05T23:30:00+00:00", to_local),
            ("2026-12-06", "00:30"),
        )

    def test_garbage_is_no_due_value(self):
        self.assertEqual(logic.parse_due("tomorrow"), (None, None))


class DayLinesTests(unittest.TestCase):
    def lines(self, items, use_due=True):
        return logic.day_lines(items, TODAY, use_due, "overdue since")

    def test_items_without_due_belong_to_today(self):
        self.assertEqual(
            self.lines([item("Milk"), item("Bread")]),
            {TODAY: ["Milk", "Bread"]},
        )

    def test_future_items_get_their_own_day(self):
        result = self.lines([item("Milk"), item("Bread", TOMORROW)])
        self.assertEqual(result, {TODAY: ["Milk"], TOMORROW: ["Bread"]})

    def test_time_comes_first_and_is_sorted(self):
        items = [
            item("Plain", TODAY),
            item("Late", TODAY, "20:30"),
            item("Early", TODAY, "08:00"),
            item("No due"),
        ]
        self.assertEqual(
            self.lines(items)[TODAY], ["08:00 Early", "20:30 Late", "Plain", "No due"]
        )

    def test_overdue_items_move_to_today_and_come_first(self):
        items = [
            item("Today", TODAY, "09:00"),
            item("Old", YESTERDAY),
            item("Older", "2026-11-28", "18:00"),
        ]
        self.assertEqual(
            self.lines(items)[TODAY],
            [
                "Older (overdue since 2026-11-28 18:00)",
                "Old (overdue since 2026-12-01)",
                "09:00 Today",
            ],
        )

    def test_due_values_can_be_ignored(self):
        items = [item("Milk", TOMORROW, "08:00"), item("Old", YESTERDAY)]
        self.assertEqual(self.lines(items, use_due=False), {TODAY: ["Milk", "Old"]})

    def test_label_is_translatable(self):
        result = logic.day_lines([item("Alt", YESTERDAY)], TODAY, True, "überfällig seit")
        self.assertEqual(result[TODAY], ["Alt (überfällig seit 2026-12-01)"])


class TextTests(unittest.TestCase):
    def test_summary_has_the_count(self):
        self.assertEqual(logic.make_summary("Shopping list", 3), "Shopping list (3)")

    def test_description_lists_the_lines(self):
        self.assertEqual(logic.make_description(["Milk", "Bread"], True), "- Milk\n- Bread")

    def test_description_is_empty_when_hidden(self):
        self.assertEqual(logic.make_description(["Milk"], False), "")


class CreateTests(unittest.TestCase):
    def test_creates_the_event_when_none_exists(self):
        self.assertEqual(
            plan([], [item("Milk"), item("Bread")]),
            logic.Plan(create=((TODAY, "Shopping list (2)", "- Milk\n- Bread"),)),
        )

    def test_nothing_to_do_for_an_empty_list_without_events(self):
        self.assertEqual(plan([], []), logic.Plan())

    def test_hidden_items_give_an_empty_description(self):
        result = plan([], [item("Milk")], show_items=False)
        self.assertEqual(result.create, ((TODAY, "Shopping list (1)", ""),))

    def test_items_with_due_days_create_one_event_per_day(self):
        items = [item("Milk"), item("Bread", TOMORROW, "20:30")]
        self.assertEqual(
            plan([], items).create,
            (
                (TODAY, "Shopping list (1)", "- Milk"),
                (TOMORROW, "Shopping list (1)", "- 20:30 Bread"),
            ),
        )

    def test_due_values_are_ignored_when_switched_off(self):
        result = plan([], [item("Bread", TOMORROW)], use_due=False)
        self.assertEqual(result.create, ((TODAY, "Shopping list (1)", "- Bread"),))


class DeleteTests(unittest.TestCase):
    def test_empty_list_removes_todays_event(self):
        events = [event("Shopping list (2)", TODAY, "today")]
        self.assertEqual(plan(events, []).delete, ("today",))

    def test_past_events_are_deleted(self):
        events = [event("Shopping list (6)", YESTERDAY, "past")]
        result = plan(events, [item("Milk")])
        self.assertEqual(result.delete, ("past",))
        self.assertEqual(len(result.create), 1)

    def test_keep_past_keeps_earlier_days(self):
        events = [event("Shopping list (6)", YESTERDAY, "past")]
        result = plan(events, [item("Milk")], keep_past=True)
        self.assertEqual(result.delete, ())
        self.assertEqual(len(result.create), 1)

    def test_keep_past_still_replaces_today(self):
        events = [
            event("Shopping list (6)", YESTERDAY, "past"),
            event("Shopping list (2)", TODAY, "today"),
        ]
        result = plan(events, [], keep_past=True)
        self.assertEqual(result.delete, ("today",))

    def test_event_of_a_day_without_items_is_deleted(self):
        events = [event("Shopping list (3)", TOMORROW, "future")]
        self.assertEqual(plan(events, []).delete, ("future",))

    def test_event_of_a_day_with_items_is_kept(self):
        events = [event("Shopping list (1)", TOMORROW, "future", "- Milk")]
        result = plan(events, [item("Milk", TOMORROW)])
        self.assertEqual(result.delete, ())
        self.assertEqual(result.update, ())
        self.assertEqual(result.create, ())

    def test_duplicates_of_a_day_are_removed(self):
        events = [
            event("Shopping list (1)", TODAY, "first", "- Milk"),
            event("Shopping list (1)", TODAY, "second", "- Milk"),
        ]
        result = plan(events, [item("Milk")])
        self.assertEqual(result.delete, ("second",))
        self.assertEqual(result, logic.Plan(delete=("second",)))


class UpdateTests(unittest.TestCase):
    def test_unchanged_event_is_left_alone(self):
        events = [event("Shopping list (1)", TODAY, "today", "- Milk")]
        self.assertEqual(plan(events, [item("Milk")]), logic.Plan())

    def test_changed_items_update_the_event_in_place(self):
        events = [event("Shopping list (1)", TODAY, "today", "- Milk")]
        result = plan(events, [item("Milk"), item("Bread")])
        self.assertEqual(
            result.update,
            (("today", TODAY, "Shopping list (2)", "- Milk\n- Bread"),),
        )
        self.assertEqual(result.create, ())
        self.assertEqual(result.delete, ())

    def test_item_moved_to_another_day_moves_the_event(self):
        events = [event("Shopping list (1)", TODAY, "today", "- Milk")]
        result = plan(events, [item("Milk", TOMORROW)])
        self.assertEqual(result.delete, ("today",))
        self.assertEqual(result.create, ((TOMORROW, "Shopping list (1)", "- Milk"),))

    def test_missing_description_counts_as_empty(self):
        events = [event("Shopping list (1)", TODAY, "today", None)]
        self.assertEqual(
            plan(events, [item("Milk")], show_items=False), logic.Plan()
        )


class OtherEventsTests(unittest.TestCase):
    def test_manual_events_are_ignored(self):
        events = [event("Shopping list Christmas", YESTERDAY, "manual")]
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
        events = [event("Shopping list (2)", YESTERDAY, None)]
        self.assertEqual(plan(events, []), logic.Plan())


class TimedSlotTests(unittest.TestCase):
    def test_slot_has_the_given_length(self):
        self.assertEqual(
            logic.timed_slot("2026-12-03", "20:30", 30),
            ("2026-12-03T20:30", "2026-12-03T21:00"),
        )

    def test_slot_can_end_on_the_next_day(self):
        self.assertEqual(
            logic.timed_slot("2026-12-03", "23:45", 30),
            ("2026-12-03T23:45", "2026-12-04T00:15"),
        )


def timed_item(uid, summary, day, time="20:30"):
    return logic.Item(summary, day, time, uid)


def timed_event(summary, start, end):
    return {"summary": summary, "start": start, "end": end}


def timed(mapping, events, items, **kwargs):
    options = {"keep_past": False, "minutes": 30, "enabled": True, **kwargs}
    return logic.plan_timed(mapping, events, items, TODAY, **options)


BREAD = timed_event("Bread", "2026-12-03T20:30", "2026-12-03T21:00")


class TimedCreateTests(unittest.TestCase):
    def test_item_with_a_time_gets_an_event(self):
        result = timed({}, {}, [timed_item("a", "Bread", TOMORROW)])
        self.assertEqual(
            result,
            logic.TimedPlan(
                create=(("a", "Bread", "2026-12-03T20:30", "2026-12-03T21:00"),)
            ),
        )

    def test_the_length_is_taken_from_the_option(self):
        result = timed({}, {}, [timed_item("a", "Bread", TOMORROW)], minutes=90)
        self.assertEqual(result.create[0][3], "2026-12-03T22:00")

    def test_items_without_a_time_get_no_event(self):
        items = [
            logic.Item("Plain", None, None, "a"),
            logic.Item("Date only", TOMORROW, None, "b"),
        ]
        self.assertEqual(timed({}, {}, items), logic.TimedPlan())

    def test_items_without_a_uid_get_no_event(self):
        items = [logic.Item("Bread", TOMORROW, "20:30")]
        self.assertEqual(timed({}, {}, items), logic.TimedPlan())

    def test_overdue_items_get_no_event(self):
        items = [timed_item("a", "Old", YESTERDAY)]
        self.assertEqual(timed({}, {}, items), logic.TimedPlan())

    def test_an_item_of_today_gets_an_event(self):
        result = timed({}, {}, [timed_item("a", "Now", TODAY, "09:00")])
        self.assertEqual(result.create[0][2], "2026-12-02T09:00")

    def test_nothing_is_created_when_switched_off(self):
        result = timed({}, {}, [timed_item("a", "Bread", TOMORROW)], enabled=False)
        self.assertEqual(result, logic.TimedPlan())

    def test_items_with_the_same_name_and_time_get_one_event_each(self):
        items = [
            timed_item("a", "Call", TOMORROW),
            timed_item("b", "Call", TOMORROW),
        ]
        self.assertEqual([c[0] for c in timed({}, {}, items).create], ["a", "b"])


class TimedUpdateTests(unittest.TestCase):
    def test_unchanged_event_is_left_alone(self):
        result = timed({"a": "e1"}, {"e1": BREAD}, [timed_item("a", "Bread", TOMORROW)])
        self.assertEqual(result, logic.TimedPlan())

    def test_new_time_updates_the_event_in_place(self):
        items = [timed_item("a", "Bread", TOMORROW, "18:00")]
        result = timed({"a": "e1"}, {"e1": BREAD}, items)
        self.assertEqual(
            result.update,
            (("e1", "Bread", "2026-12-03T18:00", "2026-12-03T18:30"),),
        )
        self.assertEqual(result.create, ())
        self.assertEqual(result.delete, ())

    def test_new_day_updates_the_event_in_place(self):
        items = [timed_item("a", "Bread", "2026-12-05")]
        result = timed({"a": "e1"}, {"e1": BREAD}, items)
        self.assertEqual(result.update[0][2], "2026-12-05T20:30")

    def test_new_name_updates_the_event_in_place(self):
        items = [timed_item("a", "Rolls", TOMORROW)]
        result = timed({"a": "e1"}, {"e1": BREAD}, items)
        self.assertEqual(result.update[0][:2], ("e1", "Rolls"))

    def test_an_event_deleted_by_hand_is_created_again(self):
        result = timed({"a": "e1"}, {}, [timed_item("a", "Bread", TOMORROW)])
        self.assertEqual(result.forget, ("a",))
        self.assertEqual(len(result.create), 1)
        self.assertEqual(result.delete, ())


class TimedDeleteTests(unittest.TestCase):
    def test_event_of_a_completed_item_is_deleted(self):
        result = timed({"a": "e1"}, {"e1": BREAD}, [])
        self.assertEqual(result, logic.TimedPlan(delete=("e1",), forget=("a",)))

    def test_event_is_deleted_when_the_time_is_removed(self):
        items = [logic.Item("Bread", TOMORROW, None, "a")]
        result = timed({"a": "e1"}, {"e1": BREAD}, items)
        self.assertEqual(result.delete, ("e1",))

    def test_event_is_deleted_when_switched_off(self):
        items = [timed_item("a", "Bread", TOMORROW)]
        result = timed({"a": "e1"}, {"e1": BREAD}, items, enabled=False)
        self.assertEqual(result.delete, ("e1",))
        self.assertEqual(result.forget, ("a",))

    def test_event_of_an_overdue_item_is_deleted(self):
        past = timed_event("Old", "2026-12-01T20:30", "2026-12-01T21:00")
        items = [timed_item("a", "Old", YESTERDAY)]
        result = timed({"a": "e1"}, {"e1": past}, items)
        self.assertEqual(result.delete, ("e1",))

    def test_keep_past_keeps_the_event_of_an_earlier_day(self):
        past = timed_event("Old", "2026-12-01T20:30", "2026-12-01T21:00")
        items = [timed_item("a", "Old", YESTERDAY)]
        result = timed({"a": "e1"}, {"e1": past}, items, keep_past=True)
        self.assertEqual(result, logic.TimedPlan(forget=("a",)))

    def test_keep_past_still_deletes_a_future_event(self):
        result = timed({"a": "e1"}, {"e1": BREAD}, [], keep_past=True)
        self.assertEqual(result.delete, ("e1",))

    def test_an_event_out_of_sight_is_deleted_by_uid(self):
        result = timed({"a": "e1"}, {}, [])
        self.assertEqual(result, logic.TimedPlan(delete=("e1",), forget=("a",)))

    def test_keep_past_forgets_an_event_out_of_sight(self):
        result = timed({"a": "e1"}, {}, [], keep_past=True)
        self.assertEqual(result, logic.TimedPlan(forget=("a",)))

    def test_events_that_are_not_mapped_are_never_touched(self):
        manual = timed_event("Dentist", "2026-12-03T09:00", "2026-12-03T10:00")
        result = timed({}, {"manual": manual}, [])
        self.assertEqual(result, logic.TimedPlan())


class CarryOverdueTests(unittest.TestCase):
    def test_overdue_items_stay_on_their_day_when_not_carried(self):
        items = [item("Old", YESTERDAY, "18:00"), item("Today")]
        result = logic.day_lines(items, TODAY, True, "overdue since", False)
        self.assertEqual(result, {YESTERDAY: ["18:00 Old"], TODAY: ["Today"]})

    def test_overdue_items_are_carried_by_default(self):
        result = logic.day_lines([item("Old", YESTERDAY)], TODAY, True, "since")
        self.assertEqual(result, {TODAY: ["Old (since 2026-12-01)"]})

    def test_an_event_is_created_for_the_due_day_of_an_overdue_item(self):
        result = plan([], [item("Old", YESTERDAY)], carry_overdue=False)
        self.assertEqual(result.create, ((YESTERDAY, "Shopping list (1)", "- Old"),))

    def test_the_event_of_an_open_overdue_item_is_kept(self):
        events = [event("Shopping list (1)", YESTERDAY, "past", "- Old")]
        result = plan(events, [item("Old", YESTERDAY)], carry_overdue=False)
        self.assertEqual(result, logic.Plan())

    def test_the_timed_event_of_an_overdue_item_is_kept(self):
        past = timed_event("Old", "2026-12-01T20:30", "2026-12-01T21:00")
        items = [timed_item("a", "Old", YESTERDAY)]
        result = timed({"a": "e1"}, {"e1": past}, items, carry_overdue=False)
        self.assertEqual(result, logic.TimedPlan())

    def test_a_timed_event_is_created_for_an_overdue_item(self):
        items = [timed_item("a", "Old", YESTERDAY)]
        result = timed({}, {}, items, carry_overdue=False)
        self.assertEqual(result.create[0][2], "2026-12-01T20:30")

    def test_the_timed_event_is_deleted_when_the_item_is_done(self):
        past = timed_event("Old", "2026-12-01T20:30", "2026-12-01T21:00")
        result = timed({"a": "e1"}, {"e1": past}, [], carry_overdue=False)
        self.assertEqual(result.delete, ("e1",))


if __name__ == "__main__":
    unittest.main()
