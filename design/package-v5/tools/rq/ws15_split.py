#!/usr/bin/env python3
"""WS15: the held-out tasks in three parts (INT-T-208). Whole kinds, ordered by a hash of their id; reads the frozen id list only, no task text and no result. Refuses to overwrite.
Part 1: version 3 alone against the stored runs. Parts 2 and 3 stay untouched by version 2 and later until the human decides."""
import hashlib, json, pathlib, sys
PK = pathlib.Path(__file__).resolve().parents[2]; SRC = PK / "inputs/rq/freeze/heldout-main-tasks.json"; OUT = PK / "inputs/rq/ws15/plans"
SHA = "d0f0ca0ef94d96a7ef9f41e0452efd0fddec0c1365067e0240ba8d0914e289cc"
raw = SRC.read_bytes(); assert hashlib.sha256(raw).hexdigest() == SHA, "the frozen task list has changed"
if list(OUT.glob("heldout-part*.json")): sys.exit("the parts exist; nothing was changed")
T = json.loads(raw)["tasks"]; K = sorted({t.split("_")[0] for t in T}, key=lambda k: hashlib.sha256(("ws15" + k).encode()).hexdigest()); assert len(K) == 139 and len(T) == 417
P = [K[:47], K[47:93], K[93:]]
for i, ks in enumerate(P, 1):
    ids = [f"{k}_{v}" for k in ks for v in (1, 2, 3)]; assert set(ids) <= set(T); f = OUT / f"heldout-part{i}.json"
    f.write_text(json.dumps({"note": f"WS15 held-out part {i} of 3; whole kinds in the order of sha256('ws15' + kind); source {SRC.name} {SHA[:16]}", "tasks": ids})); print(f.name, len(ks), "kinds", len(ids), "tasks", hashlib.sha256(f.read_bytes()).hexdigest())
assert len({k for ks in P for k in ks}) == 139
