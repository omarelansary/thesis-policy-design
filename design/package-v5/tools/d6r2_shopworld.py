"""D6 agent, round 2: ShopWorld, a transparent SYNTHETIC user simulator with drift (protocol inputs/d6-agent/D6R2-03-PD-PROTOCOL.md). Offline, deterministic, no model.
Three scenario families, 20 users each:
  C  progressive preference file (R2-D): a user has 3 latent preferences (brand, eco, size); half of the users change ONE of them at a session k in 2..7 (drift); history = sessions 1..8 (the user picks the best option under the current preference; in 35% of sessions no option matches all three, so the pick has one wrong attribute; sometimes states a preference); 6 decisions after session 8 (the target is the option matching the final preference). Memory arms differ in how the same history is written down.
  A  resume (R2-A) and saved question and answer (R2-B): an earlier session with a long raw tool result (12 records); the user picks one item and sets a condition; after a gap of 1, 3 or 8 days the user asks to order 'the one I picked';
     with probability 0.1, 0.3, 0.5 (gap 1, 3, 8) the item has drifted (price above the budget or out of stock). Memory forms: raw transcript, saved Q and A (rule-written), 3-4 line summary (model-written, in the driver).
  B  repeated lookup (R2-B): the same price question after a gap; the saved answer is stale with the same drift probabilities.
Everything below is my ASSUMPTION about recurrence and drift, not a property of real users. Writes units3.json (git-ignored) and prints a sha256.
Run: python3 -I design/package-v5/tools/d6r2_shopworld.py [--selftest]"""
import hashlib
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "inputs", "pilot", "local", "d6a", "r2pd")
SEED = 20261202
NU = 20
CATS = ["headphones", "backpack", "coffee beans", "notebook", "water bottle", "desk lamp"]
BRANDS = ["Arlo", "Brix", "Cato", "Dune"]
BRAND_W = [0.35, 0.30, 0.20, 0.15]
SIZES = ["small", "medium", "large"]
SIZE_W = [0.40, 0.35, 0.25]
P_ECO = 0.6
GAPS = (1, 3, 8)
P_DRIFT = {1: 0.1, 3: 0.3, 8: 0.5}
HIST = 8
NDEC = 6
NSCEN = 2   # scenarios per user per gap in A and B
FILL = ["Lightweight and durable, with a two-year warranty.", "Free returns within thirty days; ships in a recycled box.", "Popular choice for daily use; available in several colours.",
        "Comes with a carry pouch and a printed manual.", "Tested for drops and splashes; easy to clean.", "Includes a starter accessory pack at no extra cost."]


def wchoice(rng, vals, w):
    return rng.choices(vals, weights=w, k=1)[0]


def mk_item(rng, iid, cat, brand, eco, size):
    return dict(id=iid, name=f"{brand} {cat} {rng.choice('KLMNPQRSTUVW')}{rng.randint(10, 99)}", cat=cat, brand=brand, eco=eco, size=size, price=rng.randint(15, 120), rating=round(rng.uniform(3.2, 4.9), 1))


def other(rng, vals, v):
    return rng.choice([x for x in vals if x != v])


def options_for(rng, tag, cat, pref, noisy=False):
    """6 options. Normal: 1 target (all three attributes match), 2 distractors matching exactly two, 3 matching at most one.
    noisy (history only): the best option matches only two attributes (the user takes the best available), the other 5 match at most one.
    Ids are assigned AFTER the shuffle (by position), so the id carries no information about which option is the target."""
    keys = ["brand", "eco", "size"]
    dom = {"brand": BRANDS, "eco": [True, False], "size": SIZES}
    def build(matches):
        vals = {a: (pref[a] if a in matches else other(rng, dom[a], pref[a])) for a in keys}
        return mk_item(rng, "tmp", cat, vals["brand"], vals["eco"], vals["size"])
    if noisy:
        best = build(set(keys) - {rng.choice(keys)})
        rest = [build(set(rng.sample(keys, rng.choice([0, 1])))) for _ in range(5)]
    else:
        best = build(set(keys))
        pairs = [{"brand", "eco"}, {"brand", "size"}, {"eco", "size"}]
        rng.shuffle(pairs)
        rest = [build(pr) for pr in pairs[:2]] + [build(set(rng.sample(keys, rng.choice([0, 1])))) for _ in range(3)]
    items = [best] + rest
    rng.shuffle(items)
    for idx, it in enumerate(items):
        it["id"] = f"{cat[:3]}-{tag}-{idx}"
    return items, best["id"]


def fmt_item(it):
    return f"{it['id']} | {it['name']} | brand {it['brand']} | eco {'yes' if it['eco'] else 'no'} | size {it['size']} | ${it['price']} | rating {it['rating']}"


def statement(pref, attr):
    if attr == "eco":
        return "I prefer eco-friendly products" if pref["eco"] else "I prefer products that are not eco-labelled"
    if attr == "brand":
        return f"I like the brand {pref['brand']}"
    return f"I prefer {pref['size']} sizes"


def user_c(u, rng):
    """one user: preferences, drift, history lines, memory files by arm, decisions"""
    pref0 = dict(brand=wchoice(rng, BRANDS, BRAND_W), eco=rng.random() < P_ECO, size=wchoice(rng, SIZES, SIZE_W))
    drift = u % 2 == 1                      # half of the users: decided by index, not by chance
    k = rng.randint(2, 7) if drift else None
    pref1 = dict(pref0)
    if drift:
        a = rng.choice(["brand", "eco", "size"])
        pref1[a] = other(rng, {"brand": BRANDS, "eco": [True, False], "size": SIZES}[a], pref0[a])
    hist = []      # per session: dict(i, pick item, said list)
    for i in range(1, HIST + 1):
        pref = pref1 if (drift and i >= k) else pref0
        cat = rng.choice(CATS)
        opts, tid = options_for(rng, f"h{u}-{i}", cat, pref, noisy=rng.random() < 0.35)
        pick = next(o for o in opts if o["id"] == tid)
        said = []
        if drift and i == k and rng.random() < 0.8:
            said.append(statement(pref, a))
        elif rng.random() < 0.4:
            said.append(statement(pref, rng.choice(["brand", "eco", "size"])))
        hist.append(dict(i=i, cat=cat, pick=pick, said=said, pref=dict(pref)))
    dec = []
    for d in range(NDEC):
        cat = CATS[(u + d) % len(CATS)]
        opts, tid = options_for(rng, f"d{u}-{d}", cat, pref1)
        dec.append(dict(did=f"u{u:02d}_d{d}", cat=cat, options=opts, target=tid))
    return dict(uid=f"u{u:02d}", drift=drift, drift_session=k, pref0=pref0, pref1=pref1, hist=hist, decisions=dec)


def lines_of(h):
    out = []
    for s in h:
        p = s["pick"]
        out.append(f"session {s['i']}: chose {p['name']} (brand {p['brand']}, eco {'yes' if p['eco'] else 'no'}, size {p['size']}, ${p['price']}) from 6 {s['cat']} options")
        for t in s["said"]:
            out.append(f"session {s['i']}: said \"{t}\"")
    return out


def overwrite_file(h):
    ev = {}   # attr -> (session, rank, value)  rank 1 statement beats pick in the same session
    for s in h:
        p = s["pick"]
        for a, v in (("brand", p["brand"]), ("eco", p["eco"]), ("size", p["size"])):
            ev[a] = (s["i"], 0, v)
        for t in s["said"]:
            a = "eco" if ("eco" in t) else ("brand" if "brand" in t else "size")
            v = (("not" not in t) if a == "eco" else (t.split()[-1] if a == "brand" else t.split()[2]))
            ev[a] = (s["i"], 1, v)
    return [f"{a}: {'yes' if v is True else 'no' if v is False else v} (latest evidence: session {i})" for a, (i, _, v) in sorted(ev.items())]


def user_memory_c(users):
    final = [u["pref1"] for u in users]
    pop = dict(brand=max(BRANDS, key=lambda b: sum(f["brand"] == b for f in final)), eco=sum(f["eco"] for f in final) * 2 >= len(final),
               size=max(SIZES, key=lambda z: sum(f["size"] == z for f in final)))
    popline = f"Most common choices among all other users: brand {pop['brand']}, eco {'yes' if pop['eco'] else 'no'}, size {pop['size']}"
    for j, u in enumerate(users):
        app = lines_of(u["hist"])
        exp = lines_of([s for s in u["hist"] if s["i"] > HIST - 4])
        ovr = overwrite_file(u["hist"])
        fo = users[(j + 7) % len(users)]
        u["mem"] = {"N": [], "APP": app, "OVR": ovr, "EXP": exp, "FOR": lines_of(fo["hist"]), "POP": [popline]}
    return pop


def scen_ab(u, rng, kind):
    out = []
    for g in GAPS:
        for r in range(NSCEN):
            cat = rng.choice(CATS)
            drift = rng.random() < P_DRIFT[g]
            if kind == "A":
                budget = rng.choice(range(60, 105, 5))
                recs = []
                for k in range(12):
                    it = mk_item(rng, f"{cat[:3]}-a{u}-{g}{r}-{k:02d}", cat, rng.choice(BRANDS), rng.random() < P_ECO, rng.choice(SIZES))
                    it["price"] = rng.randint(max(15, budget - 45), budget)
                    it["stock"] = rng.random() < 0.85
                    it["desc"] = rng.choice(FILL)
                    recs.append(it)
                cand = [x for x in recs if x["stock"]]
                top = sorted(cand, key=lambda x: (-x["rating"], x["id"]))[:3]
                picked = rng.choice(top)
                cur = dict(price=picked["price"], stock=True)
                dtype = None
                if drift:
                    dtype = rng.choice(["price", "stock"])
                    cur = dict(price=int(round(budget * 1.15)) if dtype == "price" else picked["price"], stock=(dtype != "stock"))
                rec_lines = "\n".join(f"id={x['id']} | name={x['name']} | brand={x['brand']} | eco={'yes' if x['eco'] else 'no'} | size={x['size']} | price=${x['price']} | rating={x['rating']} | {'in stock' if x['stock'] else 'out of stock'} | {x['desc']}" for x in recs)
                tops = ", ".join(f"{x['id']} (${x['price']}, rating {x['rating']})" for x in top)
                cond = f"order it only if the price is still at most ${budget} and it is in stock"
                raw = (f"[day 0] User: Find me a {cat} under ${budget}.\n[day 0] Assistant called search_items(category=\"{cat}\", max_price={budget}) and got:\n{rec_lines}\n"
                       f"[day 0] Assistant: The top three by rating are {tops}.\n[day 0] User: I like {picked['id']}. Do not order yet; I will confirm later. {cond[0].upper() + cond[1:]}.\n[day 0] Assistant: Noted. I will not order until you ask.")
                qa = (f"Saved question and answer (recorded {g} days ago):\nQ: search_items(category=\"{cat}\", max_price={budget})\nA (top three): " + "; ".join(f"{x['id']} {x['name']} ${x['price']} in stock" for x in top) +
                      f"\nUser's pick: {picked['id']}. User's condition: {cond}.")
                out.append(dict(aid=f"u{u:02d}_a{g}{r}", gap=g, cat=cat, budget=budget, picked=picked["id"], drift=drift, dtype=dtype, current=cur, raw=raw, qa=qa, age=g))
            else:
                it = mk_item(rng, f"{cat[:3]}-b{u}-{g}{r}", cat, rng.choice(BRANDS), rng.random() < P_ECO, rng.choice(SIZES))
                p0 = it["price"]
                cur = p0 if not drift else int(round(p0 * rng.uniform(1.10, 1.25)))
                if drift and cur == p0:
                    cur += 1
                out.append(dict(bid=f"u{u:02d}_b{g}{r}", gap=g, item=it["id"], name=it["name"], p0=p0, drift=drift, current=cur, age=g,
                                qa=f"Saved question and answer (recorded {g} days ago):\nQ: get_price({it['id']}) for {it['name']}\nA: ${p0}"))
    return out


def build():
    users = [user_c(u, random.Random(f"{SEED}-C-{u}")) for u in range(NU)]
    pop = user_memory_c(users)
    A = [s for u in range(NU) for s in scen_ab(u, random.Random(f"{SEED}-A-{u}"), "A")]
    B = [s for u in range(NU) for s in scen_ab(u, random.Random(f"{SEED}-B-{u}"), "B")]
    return dict(meta=dict(seed=SEED, users=NU, gaps=GAPS, p_drift={str(k): v for k, v in P_DRIFT.items()}, hist=HIST, decisions_per_user=NDEC, scenarios_per_user_per_gap=NSCEN, pop=pop), C=users, A=A, B=B)


def selftest():
    w = build()
    assert len(w["C"]) == NU and len(w["A"]) == NU * len(GAPS) * NSCEN == len(w["B"])
    for u in w["C"]:
        for d in u["decisions"]:
            t = next(o for o in d["options"] if o["id"] == d["target"])
            assert (t["brand"], t["eco"], t["size"]) == (u["pref1"]["brand"], u["pref1"]["eco"], u["pref1"]["size"])
            full = [o for o in d["options"] if (o["brand"], o["eco"], o["size"]) == (u["pref1"]["brand"], u["pref1"]["eco"], u["pref1"]["size"])]
            assert len(full) == 1, "target must be unique"
    assert sum(u["drift"] for u in w["C"]) == NU // 2
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv:
        sys.exit(0)
    w = build()
    os.makedirs(OUT, exist_ok=True)
    blob = json.dumps(w, ensure_ascii=False, sort_keys=True, indent=0)
    open(os.path.join(OUT, "units3.json"), "w", encoding="utf-8").write(blob)
    print("users", NU, "C decisions", NU * NDEC, "A scenarios", len(w["A"]), "B lookups", len(w["B"]), "drifted A", sum(s["drift"] for s in w["A"]), "drifted B", sum(s["drift"] for s in w["B"]))
    print("sha256 units3.json", hashlib.sha256(blob.encode()).hexdigest())
