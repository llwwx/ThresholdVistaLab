"""Local-first project analysis and CLI."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "ThresholdVistaLab"
TAGLINE = "See classifier trade-offs at explicit thresholds without test-set selection."


def analyze(data, base_dir):
    pts = []
    for r in rows(data, "records"):
        p = num(r["score"])
        y = r["truth"]
        if not 0 <= p <= 1 or not isinstance(y, bool):
            raise ValueError("invalid binary score or label")
        pts.append((p, y))
    if not pts:
        raise ValueError("empty dataset")
    ts = data["thresholds"]
    if not isinstance(ts, list) or not ts:
        raise ValueError("need thresholds")
    thresholds = set(num(t) for t in ts)
    oper = num(data["operating_threshold"]) if "operating_threshold" in data else None
    if oper is not None:
        thresholds.add(oper)
    if any(not 0 <= t <= 1 for t in thresholds) or len(thresholds) * len(pts) > 2000000:
        raise ValueError("range or size exceeded")
    curve = []
    for threshold in sorted(thresholds):
        tp = fp = tn = fn = 0
        for p, y in pts:
            if p >= threshold:
                if y:
                    tp += 1
                else:
                    fp += 1
            elif y:
                fn += 1
            else:
                tn += 1
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        curve.append(
            {
                "threshold": threshold,
                "tp": tp,
                "fp": fp,
                "tn": tn,
                "fn": fn,
                "precision": precision,
                "recall": recall,
                "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
            }
        )
    floors = {}
    for k in ("precision", "recall"):
        if "min_" + k in data:
            v = num(data["min_" + k])
            if not 0 <= v <= 1 or oper is None:
                raise ValueError("invalid floor or absent operating threshold")
            floors[k] = v
    op = next((r for r in curve if r["threshold"] == oper), None)
    failures = [k for k, v in floors.items() if op[k] is None or op[k] < v]
    return report(
        not failures,
        {"samples": len(pts), "thresholds": len(curve), "policy_failures": len(failures)},
        {"curve": curve, "operating": op, "failures": failures},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
