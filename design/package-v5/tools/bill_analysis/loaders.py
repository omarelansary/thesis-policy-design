"""Format adapters. Only this file knows a run's on-disk layout; the rest of the package takes plain rows."""
import json


def load_calls(path, drop_predictor=False):
    """Read a trace/calls.jsonl written by the R3/P-series harnesses into row dicts."""
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if drop_predictor and r.get("predictor_call"):
                continue
            rows.append(r)
    return rows
