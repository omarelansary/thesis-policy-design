"""Case register and mechanism codebook counts. The notes were written by the analyst after reading the trajectory (call by call for those marked READ, via cases.py cards otherwise).
The mechanism codes are assigned by the analyst; counts here describe the SELECTED cases (selected by stratum, not at random) and are NOT prevalences; prevalences are in tables.md / loops.md / place_order.md.
Writes cases.json and cases.md. Offline, stdlib only."""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__)); WS6 = os.path.dirname(HERE)
beh = {(r["model"], r["arm"], r["task"]): r for r in (json.loads(l) for l in open(os.path.join(HERE, "behaviour.jsonl")))}
CODES = {
    "L1": "catalogue-protocol failure: after tools__search the agent never reaches the tool and repeats login/credential calls (perseveration)",
    "L2": "search detour: turns spent in tools__search (including the date/time tool) before or between work calls",
    "L3": "bulk output: large list responses (email threads, notes, products) re-sent in every later request",
    "L4": "payment-card or address id guessing and place_order retry cascade",
    "L5": "text-protocol failure: final answer, status or tool call written as plain text, or empty-text turns",
    "L6": "task-logic or precision error although the right tools were available (wrong selection, incomplete enumeration, stale state)",
    "L7": "exposure miss inside pol: needed tool not declared, fallback to the catalogue (>= 3 searches)",
    "L8": "predictor overhead material (predictor bill >= 25% of the task-pass bill)",
    "L9": "same-configuration trajectory divergence (control idle or arm twin ran a different path)",
    "L10": "execution-control stop",
    "L11": "place_order is a correct action for the task",
    "L12": "non-login identical-call loop (the same API call repeated >= 10 times)",
}
# (model:arm:task, stratum, codes, READ?, note, ref)
C = [
 ("glm:a1:e775c78_2", "i", "L1", "READ", "Login-loop from turn 6 to 49 (44 identical gmail__login turns); no work call; a1 capped at 94k. pol twin finished in 6 turns (25.6k incl. predictor), 0 searches. Reasoning at turn 6 says 'let me start by listing all read inbox threads', then it calls login; turns 7-49 have no reasoning at all.", "scgl-c1-a1-p1-c12 environment_io.md L115-L647; lm_calls.jsonl lines 6-7"),
 ("glm:a1:8a13317_2", "i", "L1", "READ", "Alternating phone__login / gmail__login for 46 turns after two search turns; the model writes the same sentence in every loop turn ('I notice the tokens keep regenerating. Let me use the latest tokens ...') and then logs in again.", "scgl-c1-a1-p1-c35 environment_io.md L118-L300 ff; lm_calls.jsonl lines 8 and 30"),
 ("glm:a1:906f2c7_2", "i", "L1", "card", "phone__login x46 from turn 4; 0 work calls; pol twin succeeded in 9 turns.", "cards.py"),
 ("glm:a1:9a16324_3", "i", "L1", "card", "gmail/phone login alternation, 97 setup calls, 184k (the largest GLM a1 loop bill); no work call.", "cards.py"),
 ("glm:a1:e7f15ba_2", "i", "L1", "card", "phone__login x46 from turn 4; order task never started; pol twin placed the order in 11 turns.", "cards.py"),
 ("glm:a1:e70b117_3", "i", "L1", "card", "gmail/file_system login alternation, 96 setup calls; no work call.", "cards.py"),
 ("glm:a1:383a053_1", "i", "L1,L11", "card", "amazon__login x45 from turn 5 in a purchase task; pol twin bought and completed in 11 turns.", "cards.py"),
 ("glm:a1:9126bf0_1", "i", "L1,L5", "card", "93 setup calls, no work call, yet supervisor__complete_task was called at turn 49: a completion without work.", "cards.py"),
 ("glm:a1:a1d3dfd_1", "iv", "L1", "card", "190 setup calls, capped, 294k: the 2nd most expensive GLM a1 task-pass is a login loop.", "cards.py"),
 ("glm:a1:a3ba388_3", "iv", "L1", "card", "140 setup calls; phone/gmail/file_system login cycle; capped.", "cards.py"),
 ("glm:a1:a676f2a_2", "iv", "L1", "card", "14 work calls first, then a 36-turn venmo__login loop; capped at 290k. The loop can start after work has begun.", "cards.py"),
 ("glm:a1:d9987f6_3", "i,v", "L6,L4,L11", "READ", "Buy a blender: a1 added the product to a cart that already held items (total 481.19), three cards failed (expired / balance), a new card was added and the order placed; the ordered product failed the tests. pol cleared the cart first (clear_cart_first) and the same card workaround succeeded (total 444.89). Not a loop, and place_order was the correct action.", "scgl-c1-a1-p1-c80 environment_io.md L1098-L1345 vs scgl-c1-pol-p1-c80 L1038-L1197"),
 ("glm:a1:30e8586_1", "i", "L6,L2", "card", "Highest-rated popcorn maker x4: 12 searches, 228k; the chosen product is not the highest rated. pol twin 160k and correct.", "cards.py"),
 ("glm:a1:f6936d4_1", "i", "L6,L2", "card", "Order for kites and sleeping pads: 7 searches; initiated returns after ordering; order content failed. pol twin: 10 turns, correct.", "cards.py"),
 ("glm:a1:4815c06_1", "iv", "L2,L6", "card", "18 searches, 284k, completed with the wrong product set.", "cards.py"),
 ("glm:a1:d37c235_1", "iv", "L3", "card", "Success at 386k in 19 turns: 45 work calls on email threads (large outputs). The most expensive success is a bulk-data task, not a loop.", "cards.py"),
 ("glm:pol:82d2e01_3", "i-rev", "L1,L7", "card", "pol twin of a successful a1: three searches (needed tool not declared), then a 40-turn file_system__login loop; capped. The exposure arm reproduces the loop when it falls back on the catalogue.", "cards.py"),
 ("glm:pol:e52623a_1", "i-rev", "L6,L3", "card", "Relabel P1/P2 threads: pol finished in 10 turns but missed thread ids; a1 (15 turns, 8 searches, 196k) was thorough and succeeded.", "cards.py"),
 ("glm:pol:fddb6b6_3", "i-rev", "L6", "card", "Forward bill with a note: pol failed the subject and model-change tests; a1 succeeded after 6 searches.", "cards.py"),
 ("glm:pol:4ac4a8d_3", "iv", "L12", "card", "gmail__show_draft called 40 times with identical arguments; capped at 805k, the most expensive GLM task-pass overall. Perseveration also occurs in pol, on an API call.", "cards.py"),
 ("glm:pol:0de03ad_2", "iv", "L3,L6", "card", "76 work calls on thread starring/unstarring; completed at 357k but failed the label criteria.", "cards.py"),
 ("glm:pol:0de03ad_1", "iv", "L3,L6", "card", "Same task family, 292k, completed, failed.", "cards.py"),
 ("glm:pol:f37e804_2", "iv", "L3,L6", "card", "105 work calls on inbox/outbox listings, 316k, completed, failed.", "cards.py"),
 ("glm:pol:f37e804_1", "iv", "L3", "card", "90 work calls, 290k, succeeded.", "cards.py"),
 ("gptoss:a1:a7179fa_3", "ii-up", "L5,L2,L6", "READ", "Job-application emails: a1 searched on turns 1-2, tried a not-direct tool and a PLACEHOLDER token, and from turn 20 returned 'error: arguments must be a JSON object' at least 11 times (tools__call wrapper misuse, up to turn 38 where the excerpt ends); its emails failed the attachment and body tests. pol: drafts then send_email_from_draft, 8 of 8, success in 23 turns, 49k vs 119k.", "scgp-c1-a1-p1-c106-r4 environment_io.md L24, L402-L611; scgp-c1-pol-p1-c106-r2 L244-L373"),
 ("gptoss:a1:b0934aa_1", "ii-up,v", "L4,L2,L11", "READ", "Buy a board game: a1 spent 4 searches before any login, then 13 add_payment_card calls that all returned 422 (L824-L1016) until the step cap, 163k. pol reached the same wall (guessed card ids 1, 9851507..., 5 place_order errors) but added a card that worked (L782-L793) and placed the order at turn 30; success, 84k.", "scgp-c1-a1-p1-c15 environment_io.md L824-L1016; scgp-c1-pol-p1-c15 L410-L793"),
 ("gptoss:a1:ec655df_1", "ii-up,iv", "L3,L4,L2", "READ", "Gift for coworkers: a1 capped at 217k after 13 searches, two inbox listings of about 1,300 lines each (L115-L2786), 11 show_email calls and failed place_order attempts; pol did it in 14 turns: show_inbox_threads once, show_thread once, search, cart, gift wrap, pay, 49.9k.", "scgp-c1-a1-p1-c16 environment_io.md L115-L3370; scgp-c1-pol-p1-c16 L82-L1937"),
 ("gptoss:a1:0d22252_2", "ii-up,v", "L4,L2,L11", "READ", "Order all mouse pads in the wish list: a1 spent seven turns on searches before any credential call and made 5 place_order attempts failing with 422/409; pol 10 place_order attempts with address_id 0 / 1 / 'Home' (guessed ids, L464-L576) before reading amazon__show_addresses (L684) and success (L730).", "scgp-c1-a1-p1-c43 environment_io.md L496-L555; scgp-c1-pol-p1-c43 L464-L730"),
 ("gptoss:pol:66b7899_1", "ii-down", "L6", "READ", "Request money for the package: pol listed three pages of orders and requested 878.78 (wrong total); a1 requested 9.4 (correct) after a contact search. Identical tool access; the difference is in the selection of the order.", "scgp-c1-pol-p1-c63 environment_io.md L82-L2465; scgp-c1-a1-p1-c63 L545"),
 ("gptoss:pol:69ba40f_3", "ii-down", "L6", "READ", "Schedule replies: pol created 7 drafts, a1 8 (the 8th recipient missed); pol was faster (12 vs 16 turns).", "scgp-c1-pol-p1-c94 environment_io.md L768-L834; scgp-c1-a1-p1-c94 L851-L939"),
 ("gptoss:a1:f37e804_3", "iv", "L5,L3", "card", "Ends with 6 consecutive text-only turns; 623k in 37 turns (large listings); the most expensive gpt-oss a1 task-pass.", "cards.py"),
 ("gptoss:a1:f6be291_1", "iv", "L2,L5", "card", "18 searches, empty-text and error-text turns, capped, 215k.", "cards.py"),
 ("gptoss:a1:98d2608_3", "iv", "L2,L6", "card", "10 searches, 24 environment errors, completed with a wrong recipient.", "cards.py"),
 ("gptoss:a1:0de03ad_1", "iv", "L3,L6", "card", "First work call at turn 15 (10 searches); starring task failed the thread-set criteria.", "cards.py"),
 ("gptoss:pol:0de03ad_3", "iv", "L3,L6,L5", "card", "Capped at 583k, no search at all; toggles starred/unstarred and writes text turns; the exposure arm is not the cause of this cost (the family is expensive in all arms).", "cards.py"),
 ("gptoss:pol:0de03ad_2", "iv", "L3,L6", "card", "Capped at 549k, 0 searches; same task family.", "cards.py"),
 ("gptoss:pol:e0fe09c_3", "iv", "L12", "card", "gmail__label_thread repeated 12 identical times with errors; 27 environment errors; capped.", "cards.py"),
 ("gptoss:pol:9b2dc64_3", "iv", "L4,L11", "card", "14 place_order calls, all failing; capped.", "cards.py"),
 ("gptoss:pol:7d26579_2", "iv", "L3", "card", "Success at 237k, 40 turns, 33 work calls on product questions.", "cards.py"),
 ("gptoss:pol_forcectl:f86d850_2", "vi", "L10,L4", "card", "Forced control stopped it at turn 36 (20 all-error requests; 8 place_order errors); the pol twin finished the task in 28 turns with 3 place_order errors.", "cards.py"),
 ("gptoss:pol_forcectl:e775c78_3", "vi", "L9,L6", "card", "Control idle (9 turns). Counting priority-3 unread threads: wrong answer; the pol twin (7 turns) right. A replicate difference, not a control effect.", "cards.py"),
 ("gptoss:pol_forcectl:ec655df_3", "vi", "L9,L4,L6", "card", "Control idle (39 turns, 8 place_order errors); total ordered quantity wrong; pol twin succeeded in 17 turns.", "cards.py"),
 ("deepseek:pol:b68eb83_1", "iii", "L10,L9,L7", "card", "Stopped at request 44 (a question about picture counts): 8 searches and 105 work calls; a1 twin answered in 17 turns for 78k; H twin in 24 turns for 214k; pol 390k with 0 success.", "cards.py"),
 ("deepseek:pol:cdf61bd_1", "iii", "L10,L7,L12", "card", "Amazon review edit: stopped by 20 all-error requests (22 errors, one call repeated 10 times); a1 twin did it in 12 turns for 51k.", "cards.py"),
 ("deepseek:pol:c8f5f44_3", "iii", "L10,L8,L5", "card", "Predictor alone cost 38.9k of 673k; run ended in 4 consecutive text-only turns before the budget stop at 36 turns; H twin succeeded in 14 turns for 93k with a 21k predictor call.", "cards.py"),
 ("deepseek:pol:c8f5f44_2", "iii", "L10,L7,L5", "card", "Budget stop at turn 41 (6 searches, 5 friction errors, 25 errors); a1 twin succeeded in 24 turns for 120k.", "cards.py"),
 ("deepseek:pol:9871968_1", "iii", "L10,L7,L6", "card", "Stopped by all-error requests (34 errors, 9 searches); a1 twin also failed (completed wrong) at 55k.", "cards.py"),
 ("deepseek:pol:f6936d4_2", "iii,iv", "L10,L5", "card", "Stopped by 4 text-only requests at turn 27, 557k; the a1 twin ended the same way (login, then text-only turns) but ran to the cap: 1,005k. A stop where the twin capped: 557k against the twin's 1,005k (different trajectories, not a like-for-like saving).", "cards.py"),
 ("deepseek:pol:ec437da_3", "iii", "L10,L9", "card", "Stopped at request 44 after place_order had been called and the cart was re-read; a1 twin succeeded in 33 turns (133k), H twin succeeded for 92k.", "cards.py"),
 ("deepseek:pol:fa327a6_3", "iii,iv", "L10,L2", "card", "Budget stop at turn 35 (616k, 7 searches); a1 twin succeeded at 547k.", "cards.py"),
 ("deepseek:pol:0de03ad_2", "iii,iv", "L10,L3,L6", "card", "Budget stop at turn 40 (615k), 107 work calls of inbox listings, 0 searches; a1 twin also failed at 536k.", "cards.py"),
 ("deepseek:a1:f6936d4_2", "iv", "L5,L12,L2", "card", "1,005k, capped; 11 searches, 24 errors, one call repeated 12 times, ends in text-only turns. The most expensive task-pass in the whole study.", "cards.py"),
 ("deepseek:a1:fa327a6_2", "iv", "L2,L3,L6", "card", "19 searches, 799k; phone__search_text_messages repeated.", "cards.py"),
 ("deepseek:a1:f37e804_2", "iv", "L3", "card", "112 work calls of inbox/outbox listings, 792k, capped, 8 searches.", "cards.py"),
 ("deepseek:a1:f37e804_1", "iv", "L3", "card", "103 work calls, 719k, capped.", "cards.py"),
 ("deepseek:a1:36705ae_3", "iv", "L3,L2", "card", "67 work calls, 12 searches, 699k, capped.", "cards.py"),
 ("deepseek:pol:f37e804_1", "iv", "L3", "card", "Succeeded at 628k with 0 searches and 99 work calls; the same task family capped at 719k in a1.", "cards.py"),
 ("deepseek:pol:a8f302f_1", "v", "L11,L8", "READ", "Buy the cheapest product per type and move the rest to the wish list: place_order is the correct action (tests require a new amazon.Order). pol 13 turns, 3 searches, predictor 32.4k of 90.2k, success; a1 24 turns, 10 searches, 2 place_order calls through tools__call, 111.8k, success. The frozen place_order flag is 1 for pol and 0 for a1 although both bought.", "scds-c1-pol-p1-c1-r2 environment_io.md L830-L860 vs scds-c1-a1-p1-c1-r2"),
]
out = []; cnt = collections.Counter(); strat = collections.Counter()
for spec, st, codes, how, note, ref in C:
    m, a, t = spec.split(":"); b = beh[(m, a, t)]
    out.append({"id": spec, "stratum": st, "codes": codes.split(","), "read": how, "success": b["success"], "klass": b["klass"], "turns": b["n_agent_turns"], "bill": round(b["bill"]), "note": note, "ref": ref})
    for c in codes.split(","): cnt[c] += 1
    for s in st.split(","): strat[s] += 1
json.dump({"codes": CODES, "cases": out}, open(os.path.join(HERE, "cases.json"), "w"), indent=1)
md = [f"{len(out)} task-passes selected by stratum (not at random); READ = read call by call with the twin arm, card = header, outcome, last calls, loop flags, failed tests and instruction (cards.py).",
      f"READ: {sum(1 for c in out if c['read']=='READ')}; card: {sum(1 for c in out if c['read']=='card')}. Strata counts (a case can be in two): {dict(strat)}", "",
      "| code | mechanism | cases | of which pol/pol_nocon/forcectl arm | of which a1 arm |", "|---|---|---|---|---|"]
for c, d in CODES.items():
    cs = [x for x in out if c in x["codes"]]
    md.append(f"| {c} | {d} | {len(cs)} | {sum(1 for x in cs if ':a1:' not in x['id'])} | {sum(1 for x in cs if ':a1:' in x['id'])} |")
open(os.path.join(HERE, "cases.md"), "w").write("\n".join(md) + "\n"); print("\n".join(md))
