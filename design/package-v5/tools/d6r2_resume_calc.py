"""D6 agent, round 2: the cost of RESUMING a session (R2-A), as a CALCULATION at real session sizes (the pilots' sessions are too small to show it). No model, no request.
Billing (DPR-0006 shape, as in all D6 files): fresh input 1, cache write 1.25, cache read r (0.1, 0.05, 0.025), output x5. A resume comes after a gap (a day): the cache has expired, so the first turn of the resumed
session writes the whole carried context at 1.25 and each later turn reads it at r. Carried context: RAW = the earlier transcript (S tokens); SUMMARY = a 3-to-4-line summary (s tokens); QA = saved question and answer (q tokens).
Write cost of a model-written summary, two ways, with O = 250 output tokens (the P-B notes averaged 212 completion tokens each including thinking): (i) a separate writer call that reads the S-token transcript fresh (1.25 S + 5 O); (ii) one extra turn at the end of the earlier session, while the cache is warm (r S + 5 O).
Saving per resume = (cost RAW - cost SUMMARY) over the T turns of the resumed session; break-even = number of resumes needed to repay one summary write.
Run: python3 -I design/package-v5/tools/d6r2_resume_calc.py > inputs/d6-agent/d6r2-resume-calc-output.txt"""


O = 250


def carried(tokens, turns, r):
    """cost of carrying `tokens` of context through `turns` turns of the resumed session after the cache expired"""
    return 1.25 * tokens + max(0, turns - 1) * r * tokens


def main():
    print("Cost of carrying the earlier session into a resumed session (bill-shaped units; 1 = one fresh input token), calculation only [I]")
    print(f"{'S raw':>7s} {'s summ':>7s} {'turns':>5s} {'r':>6s} {'RAW':>10s} {'SUMMARY':>9s} {'saving':>9s} {'write (i)':>10s} {'write (ii)':>10s} {'break-even resumes (i)':>23s} {'(ii)':>6s}")
    for S in (5000, 20000, 50000):
        for s in (100, 300):
            for T in (1, 5, 20):
                for r in (0.1, 0.05, 0.025):
                    raw, sm = carried(S, T, r), carried(s, T, r)
                    sav = raw - sm
                    w1, w2 = 1.25 * S + 5 * O, r * S + 5 * O
                    print(f"{S:7d} {s:7d} {T:5d} {r:6.3f} {raw:10.0f} {sm:9.0f} {sav:9.0f} {w1:10.0f} {w2:10.0f} {w1 / sav:23.2f} {w2 / sav:6.2f}")
    rows = [(S, sm_, T, r) for S in (5000, 20000, 50000) for sm_ in (100, 300) for T in (1, 5, 20) for r in (0.1, 0.05, 0.025)]
    be = {(S, sm_, T, r): (1.25 * S + 5 * O) / (carried(S, T, r) - carried(sm_, T, r)) for S, sm_, T, r in rows}
    be2 = {(S, sm_, T, r): (r * S + 5 * O) / (carried(S, T, r) - carried(sm_, T, r)) for S, sm_, T, r in rows}
    for S in (5000, 20000, 50000):
        ks = [k for k in rows if k[0] == S]
        print(f"S = {S}: break-even resumes, separate writer call (i): {min(be[k] for k in ks):.2f} to {max(be[k] for k in ks):.2f}; extra turn while the cache is warm (ii): {min(be2[k] for k in ks):.2f} to {max(be2[k] for k in ks):.2f}")
    print("\n[I] Reading: at the supervisor's 20,000-token example, a summary written by a separate call that reads the transcript fresh is repaid by about one resume (0.42 to 1.07 resumes, above 1 only when the resumed session is a single turn), "
          "and a summary written as one extra turn while the cache is still warm is repaid by about a tenth of a resume (0.05 to 0.13); the reason is that the cache has expired at resume, so the whole carried context is written again at 1.25 whereas the summary is tiny. "
          "For a 5,000-token transcript the separate call needs up to 1.28 resumes. The resume saving is large in tokens only when the earlier session is large; small sessions (like ATRBench's) show almost none.")
    print("What this does NOT show: the accuracy cost of the summary (measured only on the small ShopWorld sessions, P-D), the real size of a thinking-heavy summary write beyond P-B's 212 completion tokens per note, or how often a user really resumes (a summary that is never used is pure cost: its write is paid at every session end).")


if __name__ == "__main__":
    main()
