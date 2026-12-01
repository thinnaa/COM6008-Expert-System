# test_engine.py
# Unit tests for the expert system.
# Run with:  python -m unittest test_engine -v
#
# Most expected results come from my test plan (in the report). Each one is
# what the RAC guidance says should be suggested for those symptoms.

import unittest

from knowledge_base import RULES, ADVICE, INTERMEDIATE
from engine import run_expert_system, show_results


def conclusions(answers):
    """Helper: just the conclusion names for some answers."""
    results, fired = run_expert_system(answers)
    return [r["conclusion"] for r in results]


def fired_rules(answers):
    results, fired = run_expert_system(answers)
    return fired


def rules_for(answers, conclusion):
    """Helper: which rules supported a conclusion."""
    results, fired = run_expert_system(answers)
    for r in results:
        if r["conclusion"] == conclusion:
            return r["rules"]
    return []


class TestKnowledgeBase(unittest.TestCase):

    def test_there_are_25_rules(self):
        self.assertEqual(len(RULES), 25)

    def test_rule_ids_are_unique(self):
        ids = [rule["id"] for rule in RULES]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_conclusion_is_known(self):
        # stops typos like "weak_batery" in a rule
        for rule in RULES:
            self.assertTrue(rule["then"] in ADVICE or rule["then"] in INTERMEDIATE, rule["id"])

    def test_every_rule_can_fire(self):
        # build a case for each rule from its own conditions and check it fires
        for rule in RULES:
            answers = dict(rule["if"])
            # in-between facts have to come from the user's answers instead
            if "no_crank" in answers:
                del answers["no_crank"]
                answers["no_start"] = True
                answers["cranks"] = False
            if "cranks_no_start" in answers:
                del answers["cranks_no_start"]
                answers["no_start"] = True
                answers["cranks"] = True
            self.assertIn(rule["id"], fired_rules(answers), rule["id"] + " never fired")


class TestStartingProblems(unittest.TestCase):

    def test_no_crank_dim_lights_is_weak_battery(self):
        answers = {"no_start": True, "cranks": False, "dim_lights": True}
        self.assertIn("weak_battery", conclusions(answers))
        # shows chaining: R01 makes no_crank, then R03 uses it
        self.assertEqual(fired_rules(answers), ["R01", "R03"])

    def test_two_rules_support_weak_battery(self):
        answers = {"no_start": True, "cranks": False, "dim_lights": True, "rapid_click": True}
        self.assertEqual(rules_for(answers, "weak_battery"), ["R03", "R04"])

    def test_corroded_terminals(self):
        answers = {"no_start": True, "cranks": False, "corroded_terminals": True}
        self.assertIn("connection_issue", conclusions(answers))

    def test_single_click_normal_lights_is_starter(self):
        answers = {"no_start": True, "cranks": False, "single_click": True, "dim_lights": False}
        self.assertIn("starter_issue", conclusions(answers))

    def test_single_click_dim_lights_is_not_starter(self):
        # refinement 3: dim lights means battery, so don't blame the starter
        answers = {"no_start": True, "cranks": False, "single_click": True, "dim_lights": True}
        self.assertNotIn("starter_issue", conclusions(answers))
        self.assertIn("weak_battery", conclusions(answers))

    def test_key_not_recognised(self):
        answers = {"no_start": True, "cranks": False, "key_not_recognised": True}
        self.assertIn("immobiliser_issue", conclusions(answers))

    def test_steering_lock(self):
        answers = {"no_start": True, "cranks": False, "steering_lock_stuck": True}
        self.assertIn("steering_lock_issue", conclusions(answers))

    def test_not_in_park(self):
        answers = {"no_start": True, "cranks": False, "not_in_park": True}
        self.assertIn("gear_interlock_issue", conclusions(answers))

    def test_cranks_with_low_fuel(self):
        answers = {"no_start": True, "cranks": True, "fuel_low": True}
        self.assertEqual(conclusions(answers), ["low_fuel_issue"])

    def test_cranks_with_misfire(self):
        answers = {"no_start": True, "cranks": True, "recent_misfire": True}
        self.assertIn("ignition_issue", conclusions(answers))

    def test_cranks_fuel_ok_no_misfire(self):
        answers = {"no_start": True, "cranks": True, "fuel_low": False, "recent_misfire": False}
        self.assertIn("fuel_sensor_issue", conclusions(answers))


class TestUnknownAnswers(unittest.TestCase):
    # refinement 1: "don't know" must not be treated as "no"

    def test_unknown_misfire_does_not_fire_r12(self):
        answers = {"no_start": True, "cranks": True, "fuel_low": False, "recent_misfire": None}
        self.assertNotIn("fuel_sensor_issue", conclusions(answers))

    def test_missing_answer_does_not_fire_r12(self):
        answers = {"no_start": True, "cranks": True, "fuel_low": False}
        self.assertNotIn("fuel_sensor_issue", conclusions(answers))

    def test_unknown_lights_does_not_blame_starter(self):
        answers = {"no_start": True, "cranks": False, "single_click": True, "dim_lights": None}
        self.assertNotIn("starter_issue", conclusions(answers))

    def test_unknown_coolant_does_not_blame_cooling_parts(self):
        answers = {"temperature_warning": True, "coolant_low": None}
        self.assertNotIn("cooling_part_issue", conclusions(answers))

    def test_everything_unknown_gives_no_result(self):
        answers = {"no_start": True, "cranks": None, "dim_lights": None}
        self.assertEqual(conclusions(answers), [])
        results, fired = run_expert_system(answers)
        self.assertIn("No conclusion", show_results(results))

    def test_no_answers_gives_no_result(self):
        self.assertEqual(conclusions({}), [])


class TestWarningsAndCharging(unittest.TestCase):

    def test_charging_light(self):
        self.assertIn("charging_issue", conclusions({"charging_warning": True}))

    def test_three_rules_support_charging(self):
        # refinement 2: all supporting rules should be kept
        answers = {"charging_warning": True, "headlights_flicker": True, "engine_stalls": True,
                   "repeated_flat": True, "new_battery": True}
        self.assertEqual(rules_for(answers, "charging_issue"), ["R13", "R14", "R15"])

    def test_steam_and_oil_light_are_urgent(self):
        answers = {"visible_steam": True, "oil_pressure_warning": True}
        self.assertEqual(rules_for(answers, "stop_now"), ["R17", "R18"])

    def test_stop_now_is_shown_first_when_overheating(self):
        # refinement 4: safety warning must come before the possible causes
        answers = {"temperature_warning": True, "coolant_low": True, "visible_coolant_leak": True}
        results = conclusions(answers)
        self.assertEqual(results[0], "stop_now")
        self.assertIn("coolant_loss_issue", results)
        self.assertIn("coolant_leak_issue", results)

    def test_overheating_with_normal_coolant(self):
        answers = {"temperature_warning": True, "coolant_low": False}
        self.assertIn("cooling_part_issue", conclusions(answers))

    def test_flashing_light_is_shown_first(self):
        answers = {"check_engine_flashing": True, "check_engine_steady": True, "rough_idle": True}
        results = conclusions(answers)
        self.assertEqual(results[0], "stop_now")
        self.assertIn("diagnostic_scan", results)

    def test_steady_light_and_rough_idle(self):
        answers = {"check_engine_steady": True, "rough_idle": True}
        self.assertEqual(sorted(conclusions(answers)), ["diagnostic_scan", "engine_management_issue"])

    def test_stalling_with_low_fuel(self):
        # refinement 5: this case gave no answer before R25 was added
        answers = {"engine_stalls": True, "fuel_low": True}
        self.assertIn("low_fuel_issue", conclusions(answers))


class TestInputChecks(unittest.TestCase):

    def test_text_answer_is_rejected(self):
        with self.assertRaises(ValueError):
            run_expert_system({"no_start": "yes"})

    def test_conclusion_as_input_is_rejected(self):
        with self.assertRaises(ValueError):
            run_expert_system({"stop_now": True})

    def test_answers_are_not_changed(self):
        answers = {"no_start": True, "cranks": False}
        run_expert_system(answers)
        self.assertEqual(answers, {"no_start": True, "cranks": False})


if __name__ == "__main__":
    unittest.main(verbosity=2)
