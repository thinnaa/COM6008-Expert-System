# Car Fault Expert System - COM6008 CW1

A rule-based expert system in Python that helps a driver work out what might be wrong with their car. It uses 25 IF-THEN rules, forward chaining, "don't know" answers, WHY/HOW explanations and puts safety warnings first.

Only the Python standard library is used (Python 3.8 or newer), so there is nothing to install.

## How to run

Interactive (asks you questions):

```
python main.py
```

Answer `y`, `n` or `?` (don't know). Type `why` at any question to see which rules use that answer. At the end you can ask to see how the conclusions were reached.

Run a saved scenario:

```
python main.py scenarios/no_crank.json
python main.py scenarios/urgent_overheating.json
python main.py scenarios/unknown_answer.json
python main.py scenarios/charging.json
python main.py scenarios/stalling_low_fuel.json
```

Run the tests:

```
python -m unittest test_engine -v
```

## Files

| File | What it does |
|---|---|
| `knowledge_base.py` | The 25 rules, the advice for each conclusion and the severity levels |
| `engine.py` | Forward chaining inference engine, results and HOW explanation |
| `main.py` | Questions, WHY explanation, running scenario files |
| `test_engine.py` | 32 unit tests |
| `scenarios/` | Saved test cases as JSON |
| `evidence/` | Test output, scenario outputs and example interactive sessions |

## How it works

```
user answers (True / False / None)
   -> forward chaining: fire every rule whose conditions all match
   -> add the conclusions as new facts and go round again
   -> stop when nothing new is added
   -> sort the results so URGENT comes first
   -> show advice + the rules used
```

## Disclaimer

This is a university project. It can't diagnose a real car, and it shouldn't be used instead of a mechanic, the car handbook or a dashboard warning. Never open a hot coolant cap.
