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


def row_from_usage(task, usage, run=None, status="ok", predictor_call=False):
    """One bill_analysis row from an OpenAI-style `usage` dict (prompt_tokens, completion_tokens, prompt_tokens_details.cached_tokens,
    optional cache_write_tokens or prompt_tokens_details.cache_write_tokens). A failed request: pass status='error' and usage=None."""
    if usage is None:
        return dict(task=task, run=run, status=status, prompt=0, cached=0, completion=0, predictor_call=predictor_call)
    det = usage.get("prompt_tokens_details") or {}
    write = usage.get("cache_write_tokens") or det.get("cache_write_tokens") or 0
    row = dict(task=task, run=run, status=status, prompt=usage["prompt_tokens"], cached=det.get("cached_tokens") or 0,
               cache_write=write, completion=usage["completion_tokens"], predictor_call=predictor_call)
    comp = usage.get("completion_tokens_details") or {}
    if comp.get("reasoning_tokens") is not None:
        row["reasoning_tokens"] = comp["reasoning_tokens"]
    return row
