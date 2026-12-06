"""D6 round 3d, item 5: count every effect estimate printed in c3-b3-pooled-output.txt (round 3c) with its z = estimate / SE, so the multiplicity of the behavioural-channel look is on record. Reads the committed output file only; no data access.
Families: event-study DiD (4 groups x 4 outcomes, pooled column), strata (6 strata x 4 outcomes), contrasts against the small-change placebo (2 x 4), dose-response (3 outcomes, pooled). Heterogeneity z are listed separately (19).
Thresholds: two-sided 5% per test 1.96; Bonferroni over the 8 contrasts 2.73; over all estimates in the file 3.29 (approx.).
Run: python3 -I design/package-v5/tools/d6r3d_looks.py design/package-v5/inputs/d6-agent/round3c/c3-b3-pooled-output.txt"""
import math
import re
import sys
from statistics import NormalDist


def main(fn):
    txt = open(fn).read().splitlines()
    est = []  # (family, label, estimate, se)
    het = []
    group = None
    section = None
    for ln in txt:
        if ln.startswith("== Part 1"):
            section = "event"
        elif ln.startswith("== Strata"):
            section = "strata"
        elif ln.startswith("== Contrast"):
            section = "contrast"
        elif ln.startswith("== Part 2"):
            section = "dose"
        m = re.match(r"\s+(increase|decrease|small change|all events)", ln)
        if m and section == "event":
            group = m.group(1)
        if section == "event":
            m = re.match(r"\s+(ln\(1\+completion\) per request|tool calls per request|tool-error share of calls|session ends within 20 requests): pooled ([+-][\d.]+) \(SE ([\d.]+).*z for|\s+(ln\(1\+completion\) per request|tool calls per request|tool-error share of calls|session ends within 20 requests): pooled ([+-][\d.]+) \(SE ([\d.]+)", ln)
            if m:
                lab = m.group(1) or m.group(4)
                e = float(m.group(2) or m.group(5))
                s = float(m.group(3) or m.group(6))
                est.append(("event study", f"{group}, {lab}", e, s))
                z = re.search(r"z ([+-][\d.]+)$", ln)
                if z:
                    het.append(("event study", f"{group}, {lab}", float(z.group(1))))
        elif section == "strata":
            m = re.match(r"\s+(type [a-z ,-]+|gap [a-z0-9-]+): events", ln)
            if m:
                for lab, e, s in re.findall(r"(ln\(1\+completion\)|tool calls|tool-error share of calls|session ends within 20 requests) ([+-][\d.]+) \(SE ([\d.]+)", ln):
                    est.append(("strata", f"{m.group(1)}, {lab}", float(e), float(s)))
        elif section == "contrast":
            m = re.match(r"\s+(increase|decrease) minus small change, ([^:]+): ([+-][\d.]+) \(SE ([\d.]+)\)", ln)
            if m:
                est.append(("contrast", f"{m.group(1)} minus small, {m.group(2)}", float(m.group(3)), float(m.group(4))))
        elif section == "dose":
            m = re.match(r"\s+(ln\(requests\)|mean ln\(1\+completion\)|tool-error rate): pooled ([+-][\d.]+) \(SE ([\d.]+);", ln)
            if m:
                est.append(("dose-response", m.group(1), float(m.group(2)), float(m.group(3))))
                z = re.search(r"z\(A-B\) ([+-][\d.]+)", ln)
                if z:
                    het.append(("dose-response", m.group(1), float(z.group(1))))
    nd = NormalDist()
    print(f"estimates parsed: {len(est)}; heterogeneity z parsed: {len(het)}")
    fam = {}
    for f, lab, e, s in est:
        fam.setdefault(f, []).append((lab, e, s, e / s))
    for f, v in fam.items():
        print(f"  {f}: {len(v)} estimates; |z| >= 1.96: {sum(1 for x in v if abs(x[3]) >= 1.96)}; >= 2.3: {sum(1 for x in v if abs(x[3]) >= 2.3)}; >= 2.58: {sum(1 for x in v if abs(x[3]) >= 2.58)}; >= 2.73: {sum(1 for x in v if abs(x[3]) >= 2.73)}")
    n = len(est)
    print(f"all {n} estimates: |z| >= 1.96: {sum(1 for x in est if abs(x[2] / x[3]) >= 1.96)} (a chance count of {0.05 * n:.1f} if all were null and independent; they are not independent); >= 2.3: {sum(1 for x in est if abs(x[2] / x[3]) >= 2.3)} (chance {n * 2 * (1 - nd.cdf(2.3)):.1f}); >= 2.7: {sum(1 for x in est if abs(x[2] / x[3]) >= 2.7)}")
    print("bonferroni z: over 8 contrasts " + f"{nd.inv_cdf(1 - 0.025 / 8):.2f}; over {n} estimates {nd.inv_cdf(1 - 0.025 / n):.2f}")
    print("\nall estimates with |z| >= 2.3 (est / SE):")
    for f, lab, e, s in sorted(est, key=lambda x: -abs(x[2] / x[3])):
        if abs(e / s) >= 2.3:
            print(f"  [{f}] {lab}: {e:+.3f} (SE {s:.3f}) z {e / s:+.2f}")
    print(f"\nheterogeneity: {len(het)} z values, max |z| {max(abs(h[2]) for h in het):.2f}; |z| >= 1.96: {sum(1 for h in het if abs(h[2]) >= 1.96)}; expected by chance {0.05 * len(het):.1f}")
    print("\nthe contrast family (8) with z:")
    for lab, e, s, z in fam.get("contrast", []):
        print(f"  {lab}: {e:+.3f} (SE {s:.3f}) z {z:+.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
