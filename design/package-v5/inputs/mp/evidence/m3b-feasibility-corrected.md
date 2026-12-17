# M3b: corrected offline feasibility (2026-12-16)

Saved by the MP lead from M3b's hand-back. Independently re-checked by M5b (mp/m5b/): P2, P2@, own_naive, gate70c2 and own_task reproduce exactly from a separate brute-force; h*, net % and MDE reproduce; P3 and P4 not re-checked. Errata at the end. Scripts and outputs: `mp/m3b/` (sim_b.py, analysis_lib.py, tab1/2/3.py and .out, results_all.json, README.md).
Scope: development, in-sample, AppWorld TRAIN+DEV ground-truth required non-core APIs as a proxy for executed tools (scoring only). No model request. Labels: [F] file:line, [N] computed here, [I] interpretation, [U] unknown.

Setup [N]: 4 seeds (1, 101, 2027, 31337) x 60 users x 8 sessions x 30 draws x 12 scheme/dial configs; m=3 primary (m=1,5 in results_all.json). Calendar: session k of every user is at time index k; placebos see only sessions with index < k. P2 and P3 checked against a brute-force recomputation (identical counts). Reproduces M3's R0 column (B2 b4 own +4.3%, oracle +28.9%). Seed spread small (own h within 0.01; draw-level SD of h 0.02-0.04, SE about 0.005).

## 1. Placebos and gate (m=3, means over 4 seeds)
P1 = M3's one-donor placebo. P2 = top-3 over ALL other users' earlier sessions, scenario removed. P3 = same-family pool (scheme A only). P4 = random same-app seeds. "gate70c2" = tool used in >=70% of earlier sessions and >=2 times. "P2@" = P2 matched in seed count AND in which sessions are seeded to the own rule. s = share of sessions seeded. rho = store recall.
| Scheme | rho | own_naive h | P1 | P2 | P3 | P4 | gate70c2 s / h / P2@ h | task s / h / P2@ h |
|---|---|---|---|---|---|---|---|---|
| null | .32 | .16 | .17 | .30 | - | .06 | .12 / .23 / .28 | .18 / .36 / .26 |
| B2 b1 | .35 | .18 | .18 | .31 | - | .06 | .14 / .26 / .31 | .20 / .40 / .28 |
| B2 b2 | .39 | .22 | .19 | .32 | - | .06 | .20 / .34 / .33 | .22 / .43 / .29 |
| B2 b4 | .48 | .31 | .20 | .32 | - | .08 | .35 / .46 / .35 | .29 / .52 / .31 |
| B2 b8 | .58 | .40 | .21 | .32 | - | .09 | .46 / .54 / .36 | .38 / .57 / .32 |
| A e0 | .55 | .39 | .19 | .33 | .45 | .13 | .50 / .72 / .67 | .37 / .44 / .28 |
| A e.25 | .41 | .27 | .19 | .34 | .36 | .08 | .31 / .55 / .53 | .25 / .43 / .30 |
| A e.5 | .35 | .20 | .20 | .34 | .32 | .06 | .18 / .37 / .39 | .18 / .42 / .31 |
| C p.25 | .41 | .22 | .15 | .29 | - | .06 | .19 / .31 / .30 | .32 / .71 / .28 |
| C p.5 | .48 | .28 | .14 | .29 | - | .07 | .28 / .36 / .31 | .41 / .80 / .29 |
| C p.75 | .49 | .32 | .14 | .30 | - | .08 | .37 / .37 / .31 | .42 / .82 / .29 |
- Own_naive minus P2 (h): null -0.14, B2 b2 -0.10, B2 b4 -0.01 [-0.015, 0.000], B2 b8 +0.07, A e0 +0.06, A e.25 -0.06, C p.5 -0.015, C p.75 +0.02. Own_naive minus P1: -0.01 (null), +0.12 (b4), +0.19 (b8).
- Own_naive minus P3 (same-family pool) is negative at every A dial: -0.06, -0.09, -0.11 at e0, e.25, e.5. M3's "own = same-family placebo" holds, and the pooled family does better than one user's store.
- M3's "popularity floor 0.16-0.17" was the floor of a one-donor placebo. The pool-wide earlier-sessions floor is 0.29 to 0.34 (coverage 0.22-0.28, against own_naive 0.12-0.32).
- Real gate: theta 0.35 and 0.5 seed 61% to 99% of sessions, so they are not gates. theta 0.7 seeds 26-65% (20-40% in null, B2 b0-b2, A e.5, C p.25 only). theta 0.7 with at least two earlier uses seeds 12-50% and is in the 20-40% band at B2 b2 to b4, A e.25, C p.25 to p.75. Gated own h beats matched P2@ by +0.11 (B2 b4) and +0.18 (B2 b8), but with coverage only 0.07-0.11; in A, C and the weak B2 dials the gain is 0 to 0.05 or negative.
- Own_task (no-look-ahead idf) seeds 11-42% of sessions. Outside C it beats P2@task by 0.10-0.28 on h at low coverage (0.05-0.17). In C it is a template detector (h 0.71-0.82). Fixed-idf variant (M3's): s 0.11-0.38, similar h.
- U=20, n=7, B2 b4 / b8:
  - Task-disjoint: rho .39 / .46; own h .26 / .33; P1 .17 / .16; P2 .28 / .27; own minus P2 -0.02 / +0.06.
  - With reuse: rho .47 / .57; own h .31 / .39; P2 .31 / .30.
  - Task-disjoint gate70c2: s .31 / .41, h .40 / .45 vs P2@ .29 / .29.
  - Task-disjoint own_task: s .25 / .31, h .46 / .50 vs P2@ .26 / .26.
  - 30/30 draws feasible in all four seeds.

## 2. Break-even and bill
Calculator re-implemented with H and d as parameters; asserted equal to calc/memory_seed.py at H=5000, d=250 [F calc/memory_seed.py:34-39]. Constants: w 1.25, o 5, q 150, P 1,550.
h* (H=14,500; ranges across T=8/10/12 at r=0.08 and 0.1):
| Variant | d=140 | d=250 |
|---|---|---|
| client K=3 | 0.09 to 0.11 | 0.14 to 0.16 |
| client K=1 | 0.11 to 0.13 | 0.18 to 0.22 |
| server K=3 | 0.18 to 0.22 | 0.23 to 0.27 |
| server K=1 | 0.26 to 0.33 | 0.40 to 0.48 |
| measured credit c=0.88 | 0.06 to 0.09 | 0.11 to 0.15 |
| measured credit c=1.48 | 0.04 to 0.05 | 0.07 to 0.09 |
Full grid in tab2.out. [I] Every client cell and server K=3 at d=140 is below the realised h of both own_naive at B2 b4 (0.31) and the popularity placebo P2 (0.30-0.34). The break-even therefore cannot tell memory of this user from popularity. Only server K=1 at d=250 (h* 0.40-0.48) is cleared by own and not by P2, and only at B2 b8 or A e0.

Denominators, stated explicitly:
- 42.0k = (H+P)(w+(T-1)r)+T*o*q at H=14,500, T=10, r=0.1. A MODEL number (M5's 42k reproduced), not a measurement.
- Measured inputs: mean prompt 14,489 / 13,936 [F p1/RESULTS-P1.md:30-31]; mean uncapped A1 task-pass bill 73.2k (DS) and 50.1k (gp) reference tokens [F stagec/STAGE-C-CLOSURE-2026-12-13.md:28].
- Under credit (b) the credit scales with the bill (one request bill is 4.2k in the model), so percentages are roughly invariant to the denominator. Under D-02 (absolute tokens) a 73.2k or 50.1k denominator would scale the percentages by about 0.57 or 0.84 [I].
- Credit (a): D-02 as in calc/memory_seed.py, K=3, d=140: 2,789 tokens per needed seed against 301 per unneeded seed.
- Credit (b): c request-bills per avoided search [F STAGE-C-CLOSURE:19], c = 0.88 (DS) and 1.48 (gp), minus the longer carry of a needed seed: 3,641 and 6,161 tokens per needed seed.

Net effect, % of the A1 bill (+ = saving), T=10, r=0.1, client, H=14.5k, d=140; seed means.
| Scheme | A: naive-none | A: naive-P1 | A: naive-P2 | A: gate70c2-P2@ | A: task-P2@ | B(0.88): naive-P2 | B(1.48): naive-P2 | B(0.88): task-P2@ |
|---|---|---|---|---|---|---|---|---|
| null | +1.3 | -0.2 | -3.2 | -0.1 | +0.4 | -4.0 | -6.6 | +0.5 |
| B2 b2 | +2.7 | +0.6 | -2.2 | 0.0 | +0.7 | -2.9 | -4.7 | +0.9 |
| B2 b4 | +4.7 | +2.6 | -0.2 | +0.4 | +1.3 | -0.3 | -0.5 | +1.6 |
| B2 b8 | +6.6 | +4.2 | +1.6 | +1.0 | +1.9 | +2.0 | +3.3 | +2.5 |
| A e0 | +6.3 | +4.4 | +1.2 | +0.3 | +1.2 | +1.5 | +2.5 | +1.6 |
| A e.25 | +3.9 | +1.9 | -1.4 | +0.1 | +0.7 | -1.8 | -3.0 | +0.9 |
| C p.5 | +4.0 | +3.1 | -0.4 | +0.2 | +4.3 | -0.5 | -0.8 | +5.5 |
| C p.75 | +4.8 | +3.9 | +0.4 | +0.4 | +4.6 | +0.5 | +0.9 | +5.9 |
- Oracle (first 3 needed tools) minus none: +19.0% (D-02, d=140), +21.3% (d=250), +24.8% (c=0.88), +42.0% (c=1.48). With H=5000 it is +28.9%, M3's number.
- The measured-credit oracle exceeds Stage C's measured never-capped oracle ceilings (15% DS, 26% gp) [F STAGE-C-CLOSURE:41-42] by about 1.65x for both. Credit (b) is itself an upper bound; scaling it by about 0.6 shrinks every net figure above [I].
- Popularity alone (P2 vs none, D-02) is +4.4 to +5.3% in every scheme. P1 is +0.9 to +2.5% and P4 about -0.9 to +0.8%. A one-donor placebo understated the placebo's gain by 2 to 3 points.
- The pool-wide popularity list matches own_naive up to B2 b4 and beats it in null, B2 b1-b2, A e.25, A e.5 and C p.25 to p.5.
- Seed range for own-P2 is under 0.4 points (B2 b8 own-P2 +1.6 [+1.5, +1.8]; B2 b4 -0.2 [-0.4, 0.0]).
- U=20, n=7, task-disjoint, cell A (own-P1 / own-P2 / own-none): b4 +2.0 / -0.5 / +3.5; b8 +3.7 / +1.2 / +5.1. Cell B(0.88) own-P2: -0.7 (b4), +1.6 (b8).

## 3. Minimum detectable effect
M4 variance profiles L / M / H = 0.15 / 0.40 / 0.80 [F mp/m4/power.py]. DEFF = 1+(S-1)*0.25; N = U x S sessions per arm; 80% power, two-sided 0.05, log scale.
| Design | S | N | DEFF | MDE L / M / H (% of bill) | Task-disjoint feasible (U x n <= 147)? |
|---|---|---|---|---|---|
| U=20, n=7 | 6 | 120 | 2.25 | 13.8 / 21.5 / 29.0 | yes (140) |
| U=21, n=7 | 6 | 126 | 2.25 | 13.5 / 21.1 / 28.5 | yes (147, maximum) |
| U=30, n=7 | 6 | 180 | 2.25 | 11.4 / 18.0 / 24.4 | NO (210 tasks; reuse only) |
| U=40, n=7 | 6 | 240 | 2.25 | 10.0 / 15.8 / 21.5 | NO (280 tasks; reuse only) |
| U=30, n=4 | 3 | 90 | 1.50 | 13.1 / 20.4 / 27.6 | yes (120) |
| U=49, n=3 | 2 | 98 | 1.25 | 11.5 / 18.1 / 24.6 | yes (147) |
- Power at U=20, n=7 for a true 3% effect is 0.08 (L), 0.05 (M), 0.04 (H). For 5%: 0.16 / 0.09 / 0.06. For 12%: 0.67 / 0.31 / 0.18.
- The largest own-minus-P2 effect in any scheme and cell is 9.7%, and only for the own_task template rule in C at c=1.48 (+0.9% for naive). Excluding the template rule the maximum is +4.1% (B2 b8, c=1.48). Largest own-minus-P2 over naive/gate/task rules in the non-template schemes is about 4%.
- **The simulated own-minus-placebo effect (about -3 to +2%, up to 4% at best) is below the detectable one (13.8% even for the low-variance profile). No cell exceeds the L-MDE.** The effect against none (+1 to +7%) is also below it. A U=20 pilot can only report an unresolved result. Larger feasible designs (U=49, n=3) lower the MDE only to about 11-12% (L), at the cost of 2 returning sessions with histories of 1-2. [I]
- A paired seeded-versus-seeded contrast might have lower variance than M4's A1-versus-arm profiles [U].

## 4. Realised recurrence rho by scheme (60x8, seed range at most 0.01)
| Scheme | rho | M2 levels reachable (0.2 / 0.45 / 0.8) |
|---|---|---|
| null, B2 b0 | .32 | 0.2 only through short histories (k=1: .12; k=2: .21) |
| B2 b1 / b2 | .35 / .39 | same as null; 0.45 only after k>=5 |
| B2 b4 | .48 | 0.45 (k>=3: .48 to .59) |
| B2 b8 | .58 | 0.45 (k>=2: .55 to .65); plateau .65 |
| A e.5 / e.25 / e0 | .35 / .41 / .55 | e.5 and e.25 near 0.45 only at k>=6 to 7; e0 reaches 0.45 at k=3 and .70 at k=7 |
| C p.25 / p.5 / p.75 | .41 / .48 / .49 | 0.45 at p>=.5; 0.65 peak at k=2 for p.75; template memory |
| B2 b4 / b8, U=20 n=7 disjoint | .39 / .46 | 0.45 only at b8 |
- 0.8 is not reached by any user scheme (max .58 mean, .70 at k=7 in A e0). 0.2 as a population mean is not reachable either (null floor .32). Needs fully inside the store: 6 to 32% (B2 b4: .17; b8: .22; C p.75: .32).

## 5. Bugs and defects in M3's scripts (mp/m3/)
1. sim.py:131 and :111-113: placebo is ONE other user's first k sessions with target scenario removed (thin; shorter than own history). Main defect; pool-wide P2 is 0.10-0.14 h higher. Not look-ahead.
2. sim.py:97-99, :37 (gated35/50): k/n >= theta with no minimum count, so n=1 histories seed everything (seeded share 0.71-0.99). Not a gate.
3. sim.py:134-141: placebos not matched to the own rule's seed count or seeded sessions. Own rules can offer fewer than m seeds.
4. sim.py:27-35: tf-idf fitted on all 147 instructions including the target (mild look-ahead, admitted).
5. sim.py:18-19, :24; report2.py:8, :19: net bill computed with H=5000, d=250 and a 21.6k denominator vs measured prompt 14.5k and d about 140. Inflates the oracle to +28.9% and shrinks the placebo gain.
6. sim.py:131, :117, :136-141: placebo and random-seed draws share the rng with user generation (not common random numbers; harmless on average).
7. report2.py:17-18, :27: net credit applies one avoided search per needed seed (calc/memory_seed.py:17-19), an upper bound; no clustering or SE.
8. sim.py:132-133: same-family placebo is one random family member, A only. Pooled, it beats own (negative own-P3 at all A dials).
9. disjoint.py:21-26, :13-20: computes only own_top h and recall; silently drops infeasible draws (`if pop`); uses seed 3 vs sim.py's 1.
10. sim.py:28: `import re` after its use at line 27 (works only because the lambda is called later).
No look-ahead found in stores or donor histories; no task-reuse bug.

## 6. Summary
1. Pool-wide earlier-sessions popularity placebo (P2) has h 0.29-0.34 in every scheme, about twice the one-donor placebo (0.14-0.21) M3 used.
2. Own_naive (m=3) equals P2 at B2 b4 (0.31 vs 0.32), is below it at null, B2 b1-b2, A e.25-e.5, C p.25-p.5, and above it only at B2 b8 (+0.07), A e0 (+0.06), C p.75 (+0.02).
3. Against the same-family pool (P3) own is worse at every A dial: "memory of this user" is not separable from role in scheme A.
4. A real gate (theta 0.7, >=2 earlier uses) raises h to 0.34-0.46 at B2 b2-b4 (+0.11 over matched P2@ at b4) but covers only 0.02-0.07 of needs.
5. Net bill own-minus-P2 at H=14.5k (denominator 42.0k, a model number): -3.2 to +1.6% under D-02, -6.6 to +3.3% under the measured credit. Own-minus-none: +1.3 to +6.6%. Oracle +19% (D-02) or +25 to +42% (measured; overstates Stage C ceilings 15%/26% by about 1.65x).
6. M5's correction confirmed: oracle +28.9% was H=5000; at H=14.5k it is +19 to +21%. Break-even h* at H=14.5k is 0.09-0.22 (client), 0.18-0.48 (server); own and popularity both clear the client cells, so break-even does not discriminate.
7. MDE at U=20, n=7 is 13.8 / 21.5 / 29.0% (L/M/H); U=30 and 40 at n=7 need 210 and 280 tasks (not task-disjoint) and give 11.4 and 10.0% (L).
8. The simulated own-minus-placebo effect (at most +4%, except the template rule in C) is below the detectable one in every cell; a U=20 pilot can only be unresolved.
9. Realised rho 0.32 (null) to 0.58 (B2 b8) and 0.55 (A e0). M2's 0.45 reachable (B2 b4 and above, A e0, C p.5 and above), 0.2 only in early sessions, 0.8 by no user scheme.
10. Bugs in M3: thin placebo, no real gate, unmatched placebos, look-ahead idf, H=5000/d=250 net, rng coupling; no look-ahead in stores or donor histories.

## 7. ERRATA from M5b (applied 2026-12-16)
- Verdict: no look-ahead or leakage; numbers reproduce (brute force equals sim_b to 6 decimals for B2 b4 and null; an independent generator gives B2 b4 rho .484, own .311, P2 .323, P2@ .324; null rho .317, own .154, P2 .296). P3 and P4 not re-checked. P2 drops the target scenario from donors, which handicaps the popularity list, so it cannot explain a missing own advantage (conservative for the headline). P4 uses the user's own apps, so it is not an information-free placebo.
- h*: server K=3 d=250 is 0.24-0.28 (not 0.23-0.27); c=1.48 d=140 is 0.04-0.06.
- OVERSTATED in sec.2: "only server K=1 d=250 separates own from P2, at B2 b8 or A e0": own h .40 (b8) and .39 (A e0) vs h* .396-.485, so it is reached only at the margin (A e0 is below it); server K=1 d=140 (.26-.33) is also reached by P2 at T=8-10. Discrimination is thin.
- MDE confirmed (13.8/21.5/29.0%); power at a true 3% is .09/.06/.06 (two-sided), 5% .16/.09/.07, 12% .67/.32/.18. Convention inherited from M4: V is the per-session variance of the log ratio with N = U x S; if V were per arm the MDE would be about 1.41x larger.
- Wording fixes: own_task seeds 18-42% (11-38% is the fixed-idf variant); own_task beats P2@task by 0.10 (null) to 0.25 (b8) outside C; theta .35/.5 min-count-1 seeds 71-99% (61% is gate35 with min-count 2); "own-minus-placebo -3 to +2%, up to 4%" holds for credit (a) only (credit (b) c=1.48 naive own-P2 is -6.6 to +3.3%, template rule in C +9.7%); A e.25 reaches rho .45 at k=4-5 (only e.5 at k=6); B2 b2 reaches .46 at k=5 (b1 at k=6); credit (b) percentages are only approximately invariant to the denominator.
- What would change the headline: (a) a lower-variance own-vs-placebo contrast between two seeded arms on the same sessions (to detect 2% at U=20, n=7 needs V about 0.003; 4%: 0.011, i.e. 14-50x below profile L) which only a pilot variance measurement can show; (b) the credit scale (credit (b) is an upper bound); (c) a larger tool vocabulary (AppWorld has 64 non-core tools; the top-3 APIs are 24% of all need slots; phone.get_current_date_and_time is needed in 51 tasks); (d) the proxy (ground-truth required tools, no model behaviour); (e) template recurrence (scheme C, own_task h .71-.82, +4 to +10% vs placebo), which is not user memory.
