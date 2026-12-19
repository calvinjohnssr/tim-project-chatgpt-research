"""Strict baseline control validation; not observational evidence."""
import argparse
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
STAGES = ("core", "camb", "class", "cobaya")
PINS = {"numpy": "2.2.6", "scipy": "1.15.3", "sympy": "1.14.0",
        "camb": "1.6.5", "classy": "3.3.4.0", "cobaya": "3.5.7"}

def reject_constant(value):
    raise ValueError("Nonstandard JSON constant: " + value)

def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("Nonfinite JSON number")
    return number

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate key: " + key)
        result[key] = value
    return result

def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Expected finite number")
    return value

def check(stage, root=ROOT):
    p = root / "results" / f"control-{stage}-001.json"
    try:
        d = json.loads(p.read_text(), parse_constant=reject_constant,
                       parse_float=finite_float, object_pairs_hook=unique_pairs)
        if d["stage"] != stage or d["core_tests"] != "passed":
            return "failed"
        keys = list(PINS)[:3 + STAGES.index(stage)]
        freeze = {}
        for line in p.with_suffix(".freeze.txt").read_text().splitlines():
            if not line.strip():
                continue
            name, version = line.split("==", 1)
            name = name.lower().replace("_", "-")
            if name in freeze or not version:
                return "failed"
            freeze[name] = version
        if any(d["versions"].get(k) != PINS[k] or freeze.get(k) != PINS[k]
               for k in keys):
            return "failed"
        if stage != "core":
            c = d["camb"]
            s = number(c["sigma8"])
            if not .7 < s < 1 or abs(number(c["H0"]) - 67.4) >= .001:
                return "failed"
        if stage in ("class", "cobaya"):
            a = number(d["class"]["sigma8"])
            if not .7 < a < 1 or abs(number(d["class"]["h"]) - .674) >= .00001:
                return "failed"
            delta = abs(a / s - 1)
            if delta >= .02 or not math.isclose(
                    number(d["relative_sigma8_difference"]), delta,
                    rel_tol=1e-8, abs_tol=1e-12):
                return "failed"
        if stage == "cobaya" and abs(number(d["cobaya_toy_loglike"]) + 2) >= 1e-10:
            return "failed"
        return "passed"
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return "failed"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--through", choices=STAGES, default="cobaya")
    parser.add_argument("--root", type=pathlib.Path, default=ROOT)
    args = parser.parse_args()
    status = {s: check(s, args.root) for s in STAGES[:STAGES.index(args.through)+1]}
    print(json.dumps(status, indent=2))
    return int(any(v != "passed" for v in status.values()))

if __name__ == "__main__":
    sys.exit(main())
