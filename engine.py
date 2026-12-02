# engine.py
# The inference engine for my expert system. It uses forward chaining.

from knowledge_base import RULES, ADVICE, INTERMEDIATE, SEVERITY_NAMES


def check_answers(answers):
    for fact, value in answers.items():
        if value is not True and value is not False and value is not None:
            raise ValueError(fact + " must be True, False or None, not " + repr(value))
        if fact in ADVICE or fact in INTERMEDIATE:
            raise ValueError(fact + " is a conclusion, not something the user can answer")


def rule_matches(rule, facts):
    """Returns True only if every condition in the rule matches the facts."""
    for fact, needed in rule["if"].items():
        value = facts.get(fact)    # None if missing
        # Unknown is NOT the same as False, so an unknown fact never matches.
        # In version 1, I converted unknown answers (None) to False, which was wrong.
        if value is None:
            return False
        if value != needed:
            return False
    return True


def forward_chain(answers, rules=RULES):
    facts = dict(answers)
    fired = []
    something_new = True
    while something_new:
        something_new = False
        for rule in rules:
            if rule["id"] in fired:
                continue
            if rule_matches(rule, facts):
                fired.append(rule["id"])
                facts[rule["then"]] = True
                something_new = True
    return facts, fired


def get_results(facts, fired, rules=RULES):
    """Turn the final facts into a list of results, most serious first."""
    results = []
    for conclusion in ADVICE:
        if facts.get(conclusion) is True:
            severity, advice = ADVICE[conclusion]
            # keep ALL the rules that support this conclusion, not just the last one
            supporting = []
            for rule in rules:
                if rule["id"] in fired and rule["then"] == conclusion:
                    supporting.append(rule["id"])
            results.append({"conclusion": conclusion, "severity": severity,
                            "advice": advice, "rules": supporting})

    # sort so URGENT comes before SEE A MECHANIC before POSSIBLE CAUSE
    results.sort(key=lambda r: r["severity"], reverse=True)
    return results


def run_expert_system(answers):
    check_answers(answers)
    facts, fired = forward_chain(answers)
    return get_results(facts, fired), fired


def nice_name(conclusion):
    """weak_battery -> Weak battery"""
    return conclusion.replace("_", " ").capitalize()


def show_results(results):
    """Builds the text that is shown to the user."""
    if len(results) == 0:
        return ("No conclusion - there is not enough information to match any rule.\n"
                "If the car seems unsafe or the problem continues, get professional help.")

    lines = []
    for r in results:
        if r["conclusion"] == "stop_now":
            lines.append("*** SAFETY WARNING: stop somewhere safe and turn off the engine. ***")
            lines.append("")
            break

    number = 1
    for r in results:
        lines.append(str(number) + ". [" + SEVERITY_NAMES[r["severity"]] + "] " + nice_name(r["conclusion"]))
        lines.append("   Advice: " + r["advice"])
        lines.append("   Rules used: " + ", ".join(r["rules"]))
        number += 1

    lines.append("")
    lines.append("Note: these are possible causes, not a definite diagnosis. More than one can be true.")
    lines.append("Always follow the car handbook and a mechanic's advice.")
    return "\n".join(lines)
