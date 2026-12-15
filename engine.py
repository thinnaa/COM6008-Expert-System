# engine.py
# The inference engine for my expert system. It uses forward chaining.

from knowledge_base import RULES, ADVICE, INTERMEDIATE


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
    """Turn the final facts into a list of results."""
    results = []
    for conclusion in ADVICE:
        if facts.get(conclusion) is True:
            # keep ALL the rules that support this conclusion, not just the last one
            supporting = []
            for rule in rules:
                if rule["id"] in fired and rule["then"] == conclusion:
                    supporting.append(rule["id"])
            results.append({"conclusion": conclusion, "advice": ADVICE[conclusion],
                            "rules": supporting})
    return results


def run_expert_system(answers):
    check_answers(answers)
    facts, fired = forward_chain(answers)
    return get_results(facts, fired), fired


def show_results(results):
    if len(results) == 0:
        return "No conclusion - there is not enough information to match any rule."
    lines = []
    for r in results:
        lines.append(r["conclusion"] + ": " + r["advice"] + " (" + ", ".join(r["rules"]) + ")")
    return "\n".join(lines)
