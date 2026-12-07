"""Pad sizes for the Stage C arm A1-SP (offline; reads stored DeepSeek A1 runs; sends nothing; AUTH-075): per task, the number of non-core definitions A1 had shown by the end of its session (search results), averaged over the two stored passes and rounded, capped at 12 (the surface seeds limit).
A1-SP declares the task's needed tools plus distractors up to this number, so the surface is as large as A1's end-of-session surface without a search having to find anything.
Usage: python3 -I design/package-v5/tools/stagec_pad_file.py OUT.json"""
import glob, json, os, statistics, sys
R = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/runs-scads/"
sh = {}
for pre in ("d1-ds-a1-", "d2-ds-a1-"):
    for d in sorted(glob.glob(R + pre + "c*")):
        st = json.load(open(d + "/stats.json"))["tasks"]
        for t, r in st.items():
            if "shown" in r: sh.setdefault(t, {})[(pre, os.path.basename(d))] = r["shown"]
out = {t: min(12, int(round(statistics.mean(v.values())))) for t, v in sh.items()}
json.dump(out, open(sys.argv[1], "w"), indent=0, sort_keys=True)
vals = list(out.values()); print(len(out), "tasks; mean pad %.2f; min %d; max %d" % (statistics.mean(vals), min(vals), max(vals)))
