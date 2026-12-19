"""Is the 'policy is dearer on light tasks, cheaper on heavy tasks' gradient real or regression to the mean? Exploratory.
Quartiles of heaviness defined four ways: own a1 bill (noise of a1 enters the ratio's denominator), own policy bill (reverse), their geometric mean (Bland-Altman style),
and the mean log a1 bill of the other two models (independent noise). Also the same-configuration noise pair (DeepSeek pol vs pol_nocon) sorted by a1 bill, which is independent of both.
Writes rtm.json"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

out = {}


def quart(P, hf, model):
    srt = sorted(P, key=lambda x: hf(*x)); n = len(srt); rows = []
    for i in range(4):
        q = srt[i * n // 4:(i + 1) * n // 4]; S = scen_stats(q); r = boot_ci(S, ratio_stat, B=1000)
        rows.append({"n": len(q), "ratio": r[:3]})
    return rows


for cn in ("deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1", "deepseek:pol/nocon", "deepseek:nocon/a1"):
    model = PAIRS[cn][0]; P = pr(cn); R = {}
    def oth(t):
        v = [math.log(D[(o, "a1", t)]["bill"]) for o in MODELS if o != model and (o, "a1", t) in D]
        return sum(v) / len(v)
    R["by_B_bill"] = quart(P, lambda t, a, b: b["bill"], model)
    R["by_A_bill"] = quart(P, lambda t, a, b: a["bill"], model)
    R["by_geomean_A_B"] = quart(P, lambda t, a, b: a["bill"] * b["bill"], model)
    R["by_other_models_a1"] = quart(P, lambda t, a, b: oth(t), model)
    if cn == "deepseek:pol/nocon":
        R["by_a1_bill(independent of both arms)"] = quart(P, lambda t, a, b: D[(model, "a1", t)]["bill"] if (model, "a1", t) in D else 0, model)
    out[cn] = R
    print(cn)
    for k, rows in R.items(): print("   %-36s" % k, "  ".join("%.2f[%.2f,%.2f]" % tuple(r["ratio"]) for r in rows))
json.dump(out, open(os.path.join(HERE, "rtm.json"), "w"), indent=1)
