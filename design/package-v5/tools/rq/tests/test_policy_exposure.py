#!/usr/bin/env python3
"""Offline test of tools/rq/policy_exposure.py (run: python3 -I -B tools/rq/tests/test_policy_exposure.py; prints ALL OK).
Synthetic parts always run; the fidelity part runs only if the stored Stage C run and the AppWorld data root are present (it reads dev task text of
a stored run, offline, never a held-out file)."""
import importlib.util
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("policy_exposure", os.path.join(HERE, "..", "policy_exposure.py"))
PE = importlib.util.module_from_spec(spec)
sys.modules["policy_exposure"] = PE
spec.loader.exec_module(PE)


def fn(name, desc="d", params=()):
    return {"name": name, "description": desc, "parameters": {"type": "object", "properties": {p: {"type": "string"} for p in ("access_token",) + tuple(params)}}}


CAT = [fn("supervisor__complete_task", "Mark the task as complete."), fn("supervisor__show_profile", "Show profile."), fn("api_docs__show_app_descriptions"),
       fn("spotify__login"), fn("spotify__show_song_library", "Show songs in your song library."), fn("spotify__show_playlist_library", "Show your playlists."),
       fn("spotify__show_song", "Show song details.", ("song_id",)), fn("phone__login"), fn("phone__get_current_date_and_time", "Get the current date and time."),
       fn("phone__search_contacts", "Search your contacts by name."), fn("venmo__login"), fn("venmo__show_transactions", "Show venmo transactions of a time range."),
       fn("venmo__create_transaction", "Send money to a user."), fn("venmo__show_payment_cards", "Show payment cards.")]
NONCORE = {c["name"] for c in CAT if not PE.is_core(c["name"]) and not c["name"].startswith("api_docs")}


def rec(i, ins, apis):
    return {"id": i, "instruction": ins, "all_apis": ["supervisor.complete_task", "spotify.login"] + apis, "needed": sorted(a.replace(".", "__") for a in apis)}


RECORDS = [rec("a1_1", "How many songs are in my spotify song library this year?", ["spotify.show_song_library", "phone.get_current_date_and_time"]),
           rec("a1_2", "How many songs are in my spotify song library this month?", ["spotify.show_song_library", "phone.get_current_date_and_time"]),
           rec("a1_3", "How many songs are in my spotify song library last year?", ["spotify.show_song_library", "phone.get_current_date_and_time"]),
           rec("b2_1", "What is my longest spotify playlist?", ["spotify.show_playlist_library"]),
           rec("c3_1", "Send 5 dollars on venmo to my roommate Sam today.", ["venmo.create_transaction", "phone.search_contacts", "phone.get_current_date_and_time"]),
           rec("d4_1", "Show my venmo transactions of yesterday with my coworkers.", ["venmo.show_transactions", "phone.search_contacts", "phone.get_current_date_and_time"]),
           rec("e5_1", "Play the most liked song in my spotify library.", ["spotify.show_song_library", "spotify.show_song"])]
H = PE.history_from_records(RECORDS)
json.dumps(H)     # JSON-serialisable
assert H["n_scenarios"] == 5 and H["n_tasks"] == 7
assert abs(H["F"]["spotify__show_song_library"] - 2.0) < 1e-6        # scenario a1 counts once (three tasks share the weight), e5 once

# 1. none reproduces A1: nothing declared, predictor never called
called = []
r = PE.initial_exposure("anything", CAT, H, {"variant": "none"}, lambda p: called.append(p) or "spotify.show_song")
assert r["declare"] == [] and r["predictor_used"] is False and not called and r["why"]
r = PE.initial_exposure("anything", CAT, None, None)       # default params: none
assert r["declare"] == []

# 2. parsing (AppWorld rule)
text = "Supervisor.Show_Profile\nspotify.show_song_library\nSPOTIFY.SHOW_SONG_LIBRARY\nnot an api\nspotify.nonexistent\nphone.search_contacts\n"
p = PE.parse_predictor_output(text, CAT)
assert p[0] == "supervisor__complete_task" and p.count("spotify__show_song_library") == 1 and "spotify__nonexistent" not in p and p[-1] == "phone__search_contacts"
assert PE.parse_predictor_output("garbage only", CAT) == []
many = "\n".join(["supervisor.complete_task", "supervisor.show_profile"] + ["spotify.login", "phone.login", "venmo.login"] + ["spotify.show_song", "venmo.show_payment_cards"] * 30)
assert len(PE.parse_predictor_output(many, CAT)) <= 20

# 3. prompt: structure of the stored predictor prompt
msgs = PE.build_predictor_messages("Do the thing.", CAT, H)
assert msgs[0]["role"] == "system" and msgs[0]["content"] == PE.PREDICTOR_SYSTEM
assert msgs[1]["content"].startswith("App-wise API Descriptions:\nsupervisor:\n  complete_task: Mark the task as complete.")
assert "api_docs" not in msgs[1]["content"] and msgs[2] == {"role": "assistant", "content": "Understood."}
assert msgs[-1]["role"] == "user" and msgs[-1]["content"].startswith("# Task Instruction\nDo the thing.\n\n\nList all APIs") and (len(msgs) - 4) % 2 == 0
prompt = PE.render_predictor_prompt(msgs)
assert prompt.endswith("Now, list the APIs for the above task.") and "Do the thing." in prompt
replay = PE.ReplayPredictor({"Do the thing.": "supervisor.complete_task\nphone.search_contacts"})
assert replay(prompt).endswith("phone.search_contacts") and replay.calls == 1

# 4. model variant: only valid non-core tools; core excluded; deterministic; predictor used
ans = "supervisor.complete_task\nsupervisor.show_profile\nspotify.login\nspotify.show_song_library\nvenmo.show_payment_cards\nbogus.api"
fake = lambda pr: ans
r1 = PE.initial_exposure("How many songs?", CAT, H, {"variant": "model"}, fake)
r2 = PE.initial_exposure("How many songs?", CAT, H, {"variant": "model"}, fake)
assert r1 == r2 and r1["predictor_used"] is True and r1["declare"] == ["spotify__show_song_library", "venmo__show_payment_cards"]
assert all(t in NONCORE for t in r1["declare"])
# fallback when there is no predictor or no valid line
for pr in (None, lambda p: "nothing valid"):
    r = PE.initial_exposure("x", CAT, H, {"variant": "model"}, pr)
    assert r["declare"] == [] and "fell back to none" in r["why"]
r = PE.initial_exposure("How many songs this year?", CAT, H, {"variant": "model", "fallback": "core", "core_m": 1}, None)
assert len(r["declare"]) == 1 and "fell back to core" in r["why"]

# 5. model_plus: history-triggered tool added, capped, never core, ordered after the model's own tools
ins = "How many songs are in my spotify song library this year?"
base = PE.initial_exposure(ins, CAT, H, {"variant": "model"}, lambda p: "spotify.show_song_library")["declare"]
plus = PE.initial_exposure(ins, CAT, H, {"variant": "model_plus", "trigger_p": 0.3, "nb_gamma": 1.0}, lambda p: "spotify.show_song_library")
assert base == ["spotify__show_song_library"] and plus["declare"][0] == "spotify__show_song_library" and "phone__get_current_date_and_time" in plus["declare"]
capped = PE.initial_exposure(ins, CAT, H, {"variant": "model_plus", "trigger_p": 0.01, "max_declared": 2, "nb_gamma": 1.0}, lambda p: "spotify.show_song_library")
assert len(capped["declare"]) <= 2 and all(t in NONCORE for t in capped["declare"])

# 6. no-model variants
core = PE.initial_exposure("zzz", CAT, H, {"variant": "core", "core_m": 2})
assert len(core["declare"]) == 2 and core["declare"][0] == "phone__get_current_date_and_time" and not core["predictor_used"]
ret = PE.initial_exposure("Show my spotify playlists", CAT, H, {"variant": "retrieve", "k": 3})
assert len(ret["declare"]) == 3 and "spotify__show_playlist_library" in ret["declare"] and all(t in NONCORE for t in ret["declare"])
assert PE.initial_exposure("Show my spotify playlists", CAT, None, {"variant": "retrieve", "k": 3})["declare"]    # works without history (unseen deployment)
hh = PE.initial_exposure(ins, CAT, H, {"variant": "hist", "trigger_p": 0.3, "nb_gamma": 1.0})
assert "phone__get_current_date_and_time" in hh["declare"] and not hh["predictor_used"]
ru = PE.initial_exposure("Show my spotify playlists", CAT, H, {"variant": "retrieve_plus", "k": 2}, lambda p: "venmo.show_payment_cards")
assert "venmo__show_payment_cards" in ru["declare"] and len(ru["declare"]) >= 2
try:
    PE.initial_exposure("x", CAT, H, {"variant": "nope"})
    raise AssertionError("unknown variant must raise")
except ValueError:
    pass

# 6b. exclude_scenarios (contract v1.1) and unseen apps
Hx = PE.history_from_records(RECORDS, ["a1"])
assert Hx["n_scenarios"] == 4 and Hx["F"].get("spotify__show_song_library", 0) == 1.0
rc = PE.initial_exposure("zzz", CAT, H, {"variant": "core", "core_m": 1, "exclude_scenarios": ["a1", "c3", "d4"]})
assert len(rc["declare"]) == 1 and rc["declare"][0] != "phone__get_current_date_and_time"
r_ex = PE.initial_exposure(ins, CAT, H, {"variant": "hist", "trigger_p": 0.3, "nb_gamma": 1.0, "exclude_scenarios": ["a1", "c3", "d4"]})
assert "phone__get_current_date_and_time" not in r_ex["declare"]            # its evidence lived in the excluded scenarios
assert len(H["records"]) == 7                                                  # the passed history is not modified
CAT2 = CAT + [fn("amazon__login"), fn("amazon__show_cart", "Show the products in your shopping cart."), fn("amazon__show_orders", "Show your orders.")]
for v in ("core", "hist"):
    assert not [t for t in PE.initial_exposure("What is in my amazon shopping cart?", CAT2, H, {"variant": v, "trigger_p": 0.01, "core_m": 5})["declare"] if t.startswith("amazon__")]
ra = PE.initial_exposure("What is in my amazon shopping cart?", CAT2, H, {"variant": "retrieve", "k": 3})
assert "amazon__show_cart" in ra["declare"]                                    # unseen app: retrieval by catalogue text still proposes it
rm = PE.initial_exposure("What is in my amazon shopping cart?", CAT2, H, {"variant": "model"}, lambda pr: "amazon.show_cart")
assert rm["declare"] == ["amazon__show_cart"]

# 7. build_history: train split only; refuses non-train ids; reads only specs.json and ground_truth/required_apis.json
with tempfile.TemporaryDirectory() as root:
    def mk(t, ins_, apis):
        d = os.path.join(root, "tasks", t, "ground_truth"); os.makedirs(d)
        json.dump({"instruction": ins_}, open(os.path.join(root, "tasks", t, "specs.json"), "w")); json.dump(apis, open(os.path.join(d, "required_apis.json"), "w"))
    os.makedirs(os.path.join(root, "datasets"))
    mk("t1_1", "Play my song", ["supervisor.complete_task", "spotify.login", "spotify.play_music"]); mk("t1_2", "Play my songs", ["spotify.play_music"])
    mk("d9_1", "Dev only task", ["venmo.show_transactions"])
    open(os.path.join(root, "datasets", "train.txt"), "w").write("t1_1\nt1_2\n"); open(os.path.join(root, "datasets", "dev.txt"), "w").write("d9_1\n")
    h = PE.build_history(root)
    assert h["n_tasks"] == 2 and h["n_scenarios"] == 1 and "venmo__show_transactions" not in h["F"] and h["F"]["spotify__play_music"] == 1.0
    open(os.path.join(root, "datasets", "train.txt"), "w").write("t1_1\nd9_1\n")
    try:
        PE.build_history(root)
        raise AssertionError("a dev id in train.txt must be refused")
    except ValueError:
        pass

# 8. fidelity against a stored run (optional)
PKG = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RUN = PKG + "/inputs/pilot/local/runs-scads/scds-c1-h-p1-c1"
AW = os.path.expanduser("~/r3-work/aw-root/data")
fid = False
try:
    lm = RUN + "/experiments/outputs/scds-c1-h-p1-c1/tasks/fac291d_1/logs/lm_calls.jsonl"
    if os.path.exists(lm) and os.path.isdir(AW + "/api_docs/function_calling"):
        call = json.loads(open(lm).readline()); stored = call["input"]["messages"]
        cat = []
        for a in sorted(os.listdir(AW + "/api_docs/function_calling")):
            if a != "api_docs.json":
                cat += [d["function"] for d in json.load(open(AW + "/api_docs/function_calling/" + a))]
        hist = PE.build_history(AW)      # train split only
        assert hist["n_tasks"] == 90 and hist["n_scenarios"] == 30
        ins_ = stored[-1]["content"].split("# Task Instruction\n", 1)[1].split("\n\n\nList all APIs", 1)[0]
        mine = PE.build_predictor_messages(ins_, cat, hist)
        assert mine == [{"role": m["role"], "content": m["content"]} for m in stored], "predictor prompt differs from the stored one"   # stored messages also carry a cache_control mark on the last demonstration
        text = call["output"]["choices"][0]["message"]["content"]
        stats = json.load(open(RUN + "/stats.json"))["tasks"]["fac291d_1"]
        r = PE.initial_exposure(ins_, cat, hist, {"variant": "model"}, lambda pr: text)
        assert set(r["declare"]) == set(stats["seeds"]), (r["declare"], stats["seeds"])
        fid = True
except FileNotFoundError:
    pass
print("fidelity check against the stored Stage C run:", "done" if fid else "skipped (stored run or data root not present)")
print("ALL OK")
