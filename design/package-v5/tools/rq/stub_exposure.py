"""WS5 stub of policy_exposure (contract v1.1). Variant "none" declares nothing (A1 exactly). Variant "stub_fixed" calls the predictor once and declares the first
params['n'] non-core catalogue tools (sorted by name); it never reads any ground truth or evaluator output."""
import json


def build_history(train_dir):
    return {"source_split": "train", "stub": True, "exclude_scenarios_supported": True}


def _core(name):
    app, _, api = name.partition("__")
    return app == "supervisor" or api == "login"


def initial_exposure(instruction, catalogue, history, params, predictor=None):
    variant = params.get("variant", "stub_fixed" if params.get("n") else "none")
    if params.get("variant") == "none" or variant == "none":
        return {"declare": [], "predictor_used": False, "why": "stub: exposure none"}
    used = False
    if predictor is not None:
        predictor("Stub predictor prompt. Task: " + str(instruction)[:200] + "\nList the tools needed.")
        used = True
    names = sorted(d["name"] for d in catalogue if not _core(d["name"]) and not d["name"].startswith("api_docs__"))
    return {"declare": names[: int(params.get("n", 3))], "predictor_used": used, "why": "stub: first sorted non-core tools; excluded scenarios " + json.dumps(params.get("exclude_scenarios", []))}
