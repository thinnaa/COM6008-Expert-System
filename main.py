# main.py
# Command line interface for the car fault expert system.
#
# How to run:
#   python main.py                          -> asks you the questions
#   python main.py scenarios/no_crank.json  -> runs a saved test scenario

import sys
import json

from knowledge_base import RULES
from engine import run_expert_system, show_results, explain_how

QUESTIONS = {
    "temperature_warning": "Is the red temperature (overheating) warning light on?",
    "visible_steam": "Can you see steam coming from the engine bay?",
    "oil_pressure_warning": "Is the red oil pressure warning light on?",
    "check_engine_flashing": "Is the engine management light FLASHING?",
    "no_start": "Does the car fail to start?",
    "cranks": "Does the engine turn over (crank) when you try to start it?",
    "dim_lights": "Are the dashboard lights or headlights dim?",
    "rapid_click": "Do you hear fast repeated clicking when you turn the key?",
    "corroded_terminals": "Can you see corrosion (white/green powder) on the battery terminals?",
    "single_click": "Do you hear a single click when you turn the key?",
    "key_not_recognised": "Is there a key/immobiliser warning on the dashboard?",
    "steering_lock_stuck": "Is the key stuck because the steering lock is on?",
    "not_in_park": "Automatic cars only: is the gear selector NOT in Park or Neutral?",
    "fuel_low": "Is the fuel gauge nearly empty?",
    "recent_misfire": "Has the engine been misfiring (jerking/stuttering) recently?",
    "charging_warning": "Does the battery/charging light come on while the engine is running?",
    "headlights_flicker": "Do the headlights or electrics flicker?",
    "engine_stalls": "Has the engine been stalling?",
    "repeated_flat": "Does the battery keep going flat?",
    "new_battery": "Was the battery replaced recently?",
    "coolant_low": "Is the coolant level low? (only check when the engine is COLD)",
    "visible_coolant_leak": "Can you see a coolant leak under the car?",
    "check_engine_steady": "Is the engine management light on but NOT flashing?",
    "rough_idle": "Does the engine idle roughly?",
}


def why(fact):
    """WHY explanation - tells the user which rules need this answer."""
    print("   I'm asking because these rules use this answer:")
    for rule in RULES:
        if fact in rule["if"]:
            print("     " + rule["id"] + " -> " + rule["then"] + ": " + rule["because"])


def ask(fact):
    """Ask one yes/no question. Returns True, False or None (don't know)."""
    while True:
        reply = input(QUESTIONS[fact] + " (y/n/?/why) ").strip().lower()
        if reply in ["y", "yes"]:
            return True
        elif reply in ["n", "no"]:
            return False
        elif reply in ["?", "", "dont know", "don't know"]:
            return None
        elif reply == "why":
            why(fact)
        else:
            print("Please type y, n, ? (don't know) or why")


def ask_questions():
    """
    Asks the questions in a sensible order. Some questions are only asked
    if they are relevant, e.g. we only ask about clicking if the car won't crank.
    """
    answers = {}

    # safety questions first
    for fact in ["temperature_warning", "visible_steam", "oil_pressure_warning", "check_engine_flashing"]:
        answers[fact] = ask(fact)

    # starting problems
    answers["no_start"] = ask("no_start")
    if answers["no_start"] == True:
        answers["cranks"] = ask("cranks")
        if answers["cranks"] == False:
            for fact in ["dim_lights", "rapid_click", "corroded_terminals", "single_click",
                         "key_not_recognised", "steering_lock_stuck", "not_in_park"]:
                answers[fact] = ask(fact)
        elif answers["cranks"] == True:
            answers["fuel_low"] = ask("fuel_low")
            answers["recent_misfire"] = ask("recent_misfire")
    elif answers["no_start"] == False:
        answers["fuel_low"] = ask("fuel_low")

    # charging problems
    for fact in ["charging_warning", "headlights_flicker", "engine_stalls", "repeated_flat"]:
        answers[fact] = ask(fact)
    if answers["repeated_flat"] == True:
        answers["new_battery"] = ask("new_battery")

    # overheating follow up questions
    if answers["temperature_warning"] == True:
        answers["coolant_low"] = ask("coolant_low")
        answers["visible_coolant_leak"] = ask("visible_coolant_leak")

    # engine light
    answers["check_engine_steady"] = ask("check_engine_steady")
    if answers["check_engine_steady"] == True:
        answers["rough_idle"] = ask("rough_idle")

    return answers


def main():
    print("========================================")
    print("   CAR FAULT EXPERT SYSTEM (COM6008)")
    print("========================================")

    if len(sys.argv) > 1:
        # run a saved scenario file instead of asking questions
        with open(sys.argv[1]) as f:
            answers = json.load(f)
        print("Running scenario:", sys.argv[1])
        results, fired = run_expert_system(answers)
        print()
        print(show_results(results))
        print()
        print(explain_how(fired))
        return

    print("Answer y (yes), n (no) or ? (don't know).")
    print("Type 'why' to see why a question is being asked.")
    print("Never touch hot engine parts to answer a question!")
    print()

    answers = ask_questions()
    results, fired = run_expert_system(answers)

    print()
    print("================ RESULTS ================")
    print(show_results(results))

    if len(fired) > 0:
        print()
        if input("Do you want to see how I reached this? (y/n) ").strip().lower() in ["y", "yes"]:
            print(explain_how(fired))


if __name__ == "__main__":
    main()
