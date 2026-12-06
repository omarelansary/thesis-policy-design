"""Expected expenditure of Stage-B-sized runs (E0 stage A + E1a stage A plan sizes) on candidate commercial routes (lead, 2026-12-06; no request; stdlib only).
Prices are USD per 1M tokens AS READ on the provider pages on 2026-12-06 (fetch reports in WD-145); pages carried no date stamp. Nominal tokens = chars/4 of the plan prompts; real counts will differ (gibberish text tokenises
worse; Anthropic's newer tokenizer gives about 30% more tokens): factors 1.0 and 1.6 are shown. LOW = first request of each family written once, all later requests read from the cache (full retention);
HIGH = every request billed at the fresh input price (no cache hit at all). Output tokens: max_tokens 1 (E0) and 64 (E1a) at the output price, counted at the maximum."""
import json, sys, glob, os
sys.path.insert(0, '/home/omar/Documents/thesis-policy-design/design/package-v5/tools')
import e_probe as E
PL = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/e0e1a/plans/'
PRICE = {  # name: (fresh_in, cached_read, write, out)
 "OpenAI gpt-6-luna (30m write)": (0.10, 0.01, 0.125, 0.50),
 "OpenAI gpt-5.4-nano (no write price listed: fresh)": (0.20, 0.02, 0.20, 1.25),
 "OpenAI gpt-5.4-mini (no write price listed: fresh)": (0.75, 0.075, 0.75, 4.50),
 "OpenAI gpt-6.1-terra (30m write)": (1.00, 0.05, 1.25, 5.00),
 "Anthropic Haiku 5.5 (prompt <= 100k tokens; 5m write)": (0.10, 0.01, 0.125, 0.50),
 "Anthropic Sonnet 5.5 (5m write)": (2.00, 0.10, 2.50, 10.00),
 "DeepSeek deepseek-flash off-peak (no write price: miss)": (0.15, 0.003, 0.15, 0.60),
 "DeepSeek deepseek-flash peak (no write price: miss)": (0.30, 0.006, 0.30, 1.20),
}
def volumes(plan_files):
    first = rest = out = 0.0; n = 0
    for pf in plan_files:
        p = json.load(open(pf)); E.materialise(p)
        for f in p["families"]:
            for i, st in enumerate(f["steps"]):
                t = len(json.dumps({"t": st["body"]["tools"], "m": st["body"]["messages"]})) / 4
                if i == 0: first += t
                else: rest += t
                out += p["max_tokens"]; n += 1
    return first, rest, out, n
for label, files in (("E0 stage A + E1a stage A (one model)", [PL + "e0A-minimax.json", PL + "e1aA-minimax.json"]), ("Stage 0 (3 families)", [PL + "s0-minimax.json"])):
    first, rest, out, n = volumes(files)
    print(f"\n## {label}: {n} requests; nominal input tokens {first/1e6:.1f} M first-in-family + {rest/1e6:.1f} M later = {(first+rest)/1e6:.1f} M; output at most {out/1e6:.3f} M")
    for name, (fi, cr, wr, o) in PRICE.items():
        row = []
        for fac in (1.0, 1.6):
            lo = (first * fac * wr + rest * fac * cr + out * o) / 1e6; hi = ((first + rest) * fac * fi + out * o) / 1e6; row.append((lo, hi))
        print(f"  {name:62s} factor 1.0: ${row[0][0]:7.2f} to ${row[0][1]:7.2f} | factor 1.6: ${row[1][0]:7.2f} to ${row[1][1]:7.2f}")
