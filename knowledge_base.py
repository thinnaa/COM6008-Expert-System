# knowledge_base.py
# Knowledge base for my car fault expert system (COM6008 CW1).
#
# Every rule is written as IF <all conditions are true> THEN <conclusion>.
# Facts can be True, False or None (None = the user doesn't know).
#
# Where the knowledge came from:
#   - RAC guide "Help! My car won't start, what should I do?" (Cotton, 2026)
#   - RAC guide on dashboard warning lights (Powell, 2026)
# I grouped the rules into the same areas as those guides.

RULES = [
    # ---------- Step 1: what kind of starting problem is it? ----------
    # These two rules make "in-between" facts that later rules use.
    {"id": "R01", "if": {"no_start": True, "cranks": False}, "then": "no_crank",
     "because": "The engine does not turn over when you try to start it."},
    {"id": "R02", "if": {"no_start": True, "cranks": True}, "then": "cranks_no_start",
     "because": "The engine turns over but does not start."},

    # ---------- Engine will not crank ----------
    {"id": "R03", "if": {"no_crank": True, "dim_lights": True}, "then": "weak_battery",
     "because": "No cranking and dim lights point to a weak 12V battery."},
    {"id": "R04", "if": {"no_crank": True, "rapid_click": True}, "then": "weak_battery",
     "because": "Fast repeated clicking with no cranking usually means not enough battery power."},
    {"id": "R05", "if": {"no_crank": True, "corroded_terminals": True}, "then": "connection_issue",
     "because": "Corrosion on the battery terminals can stop the current getting through."},
    {"id": "R06", "if": {"no_crank": True, "single_click": True, "dim_lights": False}, "then": "starter_issue",
     "because": "One click while the lights are normal suggests a starter motor/circuit problem."},
    {"id": "R07", "if": {"no_crank": True, "key_not_recognised": True}, "then": "immobiliser_issue",
     "because": "If the key is not recognised the immobiliser can stop the car starting."},
    {"id": "R08", "if": {"no_crank": True, "steering_lock_stuck": True}, "then": "steering_lock_issue",
     "because": "A stuck steering lock can stop the ignition key from turning."},
    {"id": "R09", "if": {"no_crank": True, "not_in_park": True}, "then": "gear_interlock_issue",
     "because": "Automatic cars will not start unless they are in Park or Neutral."},

    # ---------- Engine cranks but will not start ----------
    {"id": "R10", "if": {"cranks_no_start": True, "fuel_low": True}, "then": "low_fuel_issue",
     "because": "Very low fuel can explain the engine cranking but not starting."},
    {"id": "R11", "if": {"cranks_no_start": True, "recent_misfire": True}, "then": "ignition_issue",
     "because": "Recent misfiring can point to an ignition fault (but other causes are possible)."},
    {"id": "R12", "if": {"cranks_no_start": True, "fuel_low": False, "recent_misfire": False},
     "then": "fuel_sensor_issue",
     "because": "Enough fuel and no misfiring leaves fuel delivery or a sensor fault as likely causes."},

    # ---------- Charging system ----------
    {"id": "R13", "if": {"charging_warning": True}, "then": "charging_issue",
     "because": "A battery/charging light while driving suggests a charging system fault."},
    {"id": "R14", "if": {"headlights_flicker": True, "engine_stalls": True}, "then": "charging_issue",
     "because": "Flickering lights together with stalling can be caused by a charging fault."},
    {"id": "R15", "if": {"repeated_flat": True, "new_battery": True}, "then": "charging_issue",
     "because": "A new battery that keeps going flat means the car is probably not charging it."},

    # ---------- Red warnings: stop driving ----------
    {"id": "R16", "if": {"temperature_warning": True}, "then": "stop_now",
     "because": "A red temperature warning can mean the engine is dangerously overheating."},
    {"id": "R17", "if": {"visible_steam": True}, "then": "stop_now",
     "because": "Steam from the engine bay can mean serious overheating or hot coolant escaping."},
    {"id": "R18", "if": {"oil_pressure_warning": True}, "then": "stop_now",
     "because": "A red oil pressure light means the engine should be turned off as soon as it is safe."},

    # ---------- Overheating causes ----------
    {"id": "R19", "if": {"temperature_warning": True, "coolant_low": True}, "then": "coolant_loss_issue",
     "because": "Overheating with low coolant suggests coolant is being lost."},
    {"id": "R20", "if": {"temperature_warning": True, "visible_coolant_leak": True}, "then": "coolant_leak_issue",
     "because": "A visible coolant leak with overheating needs a mechanic to look at it."},
    {"id": "R21", "if": {"temperature_warning": True, "coolant_low": False}, "then": "cooling_part_issue",
     "because": "Overheating with normal coolant suggests a part like the thermostat, fan or pump."},

    # ---------- Engine management light ----------
    {"id": "R22", "if": {"check_engine_flashing": True}, "then": "stop_now",
     "because": "A flashing engine light can mean a serious engine fault."},
    {"id": "R23", "if": {"check_engine_steady": True}, "then": "diagnostic_scan",
     "because": "A steady engine light means the fault codes should be read by a garage."},
    {"id": "R24", "if": {"check_engine_steady": True, "rough_idle": True}, "then": "engine_management_issue",
     "because": "Rough idling with the engine light on suggests an engine management/misfire fault."},

    # ---------- Added after testing (see the refinement section of my report) ----------
    {"id": "R25", "if": {"engine_stalls": True, "fuel_low": True}, "then": "low_fuel_issue",
     "because": "Stalling with an almost empty tank can just be caused by running out of fuel."},
]

# In-between conclusions. They are used by other rules but are not shown
# to the user as a final answer.
INTERMEDIATE = ["no_crank", "cranks_no_start"]

# Severity levels (used to put the most serious result first)
URGENT = 3
MECHANIC = 2
POSSIBLE = 1

SEVERITY_NAMES = {URGENT: "URGENT", MECHANIC: "SEE A MECHANIC", POSSIBLE: "POSSIBLE CAUSE"}

# Final conclusions -> (severity, advice to show the user)
ADVICE = {
    "stop_now": (URGENT, "Stop somewhere safe, turn the engine off and call for breakdown help. "
                         "Never open a hot coolant cap."),
    "charging_issue": (MECHANIC, "Don't keep driving with the charging light on. Get the car inspected or recovered."),
    "coolant_loss_issue": (MECHANIC, "Let the engine cool down fully and get the cooling system checked."),
    "coolant_leak_issue": (MECHANIC, "Don't drive while it is overheating. Arrange recovery and a cooling system repair."),
    "cooling_part_issue": (MECHANIC, "Get the thermostat, cooling fan and water pump checked."),
    "diagnostic_scan": (MECHANIC, "Get a garage to read the fault codes."),
    "weak_battery": (POSSIBLE, "Get the 12V battery and its connections tested."),
    "connection_issue": (POSSIBLE, "Get the battery terminals and cables checked and cleaned by a professional."),
    "starter_issue": (POSSIBLE, "Get the starter motor and its wiring checked."),
    "immobiliser_issue": (POSSIBLE, "Try the spare key and check the handbook. If it still fails, see a technician."),
    "steering_lock_issue": (POSSIBLE, "Turn the steering wheel gently while turning the key. Don't force the key."),
    "gear_interlock_issue": (POSSIBLE, "Put your foot on the brake and make sure the gear selector is in Park or Neutral."),
    "low_fuel_issue": (POSSIBLE, "Check the fuel level and refuel when it is safe to do so."),
    "ignition_issue": (POSSIBLE, "Get the ignition system checked (spark plugs, coils)."),
    "fuel_sensor_issue": (POSSIBLE, "Get the fuel pump and sensors checked by a mechanic."),
    "engine_management_issue": (POSSIBLE, "Get the engine checked for a misfire or engine management fault."),
}
