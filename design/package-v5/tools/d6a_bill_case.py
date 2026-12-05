"""D6 agent, Phase H sketch: expected net saving of m seeded tools per session, as a share of the deferral bill, from the formulas of calc/memory_seed.py and calc/regime_bill.py (copied; same constants).
Derived arithmetic [D], no measurement. Inputs are the measured seed precisions h of D6A-02 and D6A-04 and ASSUMED session shapes (T requests, D discoveries per session, K = 3 matches, d = 250 tokens per definition).
net = m * (h * saving - (1 - h) * cost) per session;  deferral bill = regime_bill.deferral(n, d, T, r, D, mode);  share = net / bill  (positive = seeding cheaper). SCOPE: the bill of the TOOL BLOCK only (prefix, searches, discovered definitions), as in regime_bill.py; NOT the whole session bill (history, outputs, tool results), so the share of the total bill is smaller.
Run: python3 -I design/package-v5/tools/d6a_bill_case.py"""
W, O, H, Q, K, CORE, SEARCH, d = 1.25, 5.0, 5000, 150, 3, 5, 300, 250
P = CORE * d + SEARCH


def saving(t, r, mode, k=K):
    s = ((H + P) * r if mode == "client" else 0) + O * Q
    return s + (k - 1) * d * (W + (t / 2) * r) - d * r * ((t - 1) - t / 2)


def cost(t, r):
    return d * (W + (t - 1) * r)


def deferral(n, t, r, disc, mode):
    reqs = t + (disc if mode == "client" else 0)
    prefix = P * (W + (reqs - 1) * r)
    per_disc = (H * r if mode == "client" else 0) + O * Q + K * d * (W + (t / 2) * r)
    return prefix + disc * per_disc


def net(m, h, t, r, mode):
    return m * (h * saving(t, r, mode) - (1 - h) * cost(t, r))


if __name__ == "__main__":
    assert abs(net(3, 0.0, 10, 0.1, "client") + 3 * cost(10, 0.1)) < 1e-9
    print("share of the deferral TOOL-BLOCK bill saved by m = 3 seeds (positive = cheaper); catalogue n = 400 (AppWorld-like), D = 4 discoveries per session, K = 3, d = 250")
    print(f"{'mode':7s}{'r':>6}{'T':>4} " + "".join(f"{'h=' + str(h):>9}" for h in (0.1, 0.16, 0.3, 0.35, 0.6, 0.9)) + "   (h* for these: " + "client/server")
    for mode in ("client", "server"):
        for r in (0.1, 0.025):
            for t in (10, 30):
                b = deferral(400, t, r, 4, mode)
                hs = cost(t, r) / (saving(t, r, mode) + cost(t, r))
                print(f"{mode:7s}{r:>6}{t:>4} " + "".join(f"{net(3, h, t, r, mode) / b:>9.3f}" for h in (0.1, 0.16, 0.3, 0.35, 0.6, 0.9)) + f"   h*={hs:.2f}")
    print("\nexpected h for a mix: h = s * 0.90 + (1 - s) * 0.35 (AppWorld sibling / cold, m = 3); s = share of tasks with an earlier same-template task")
    for s in (0.0, 0.1, 0.3, 0.67):
        h = s * 0.90 + (1 - s) * 0.35
        r10 = net(3, h, 30, 0.1, "client") / deferral(400, 30, 0.1, 4, "client")
        r25 = net(3, h, 10, 0.025, "server") / deferral(400, 10, 0.025, 4, "server")
        print(f"  s = {s:.2f}: h = {h:.2f}; saving share: client r=0.1 T=30 {r10:+.3f}; server r=0.025 T=10 {r25:+.3f}")
