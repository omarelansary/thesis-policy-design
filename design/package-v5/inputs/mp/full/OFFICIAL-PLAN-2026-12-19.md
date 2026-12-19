---
type: "design-draft"
status: "The official plan of the full run of pilot P as made offline on 2026-12-19 (AUTH-087). NOT A GO. A change of provider or price at go time changes the plan hash and the plan is then made again"
authorization: "AUTH-087; INT-T-163, INT-T-164"
---
# Pilot P full run: the official plan (made 2026-12-19, nothing run)

| Item | Value |
|---|---|
| Plan sha256 | `49d8df8145d8b8847a2ea0c8388f9240e1037d1a45496c364a3af1706babd594` (`plan-full-2026-12-19.json`; the live copy is `~/r3-work/mp-full-plan.json`) |
| Steps | a1, primary-b8, primary-b0, ctl1, optall-b8, optall-b0, ctl2, opt2-b8, opt2-b0, ctl3, optgate-b8, optgate-b0, ctl4 |
| Task-runs planned | 3,107 (A1 147; primary 480 + 480; m_all pair 240 + 240; second group 480 + 480; m_gate pair 240 + 240; four controls of 20) |
| Population b8 | scheme B2, beta 8, nseed 2, U 20, n 7, **generator seed 20261219**, manifest sha256 `33ab3e0ec740f11ac2bd9a1d051903aa08c26f09e7d2dd0c2b4217a95d6337f7`, realised rho 0.470 (`manifest-b8-seed20261219.json`) |
| Population b0 | scheme B2, beta 0, nseed 2, U 20, n 7, **generator seed 20261220**, manifest sha256 `9ec7cfb123b47f378a358bb42495ae9ed4cb78f63462c582dceee40914e92de1`, realised rho 0.299 (`manifest-b0-seed20261220.json`) |
| Other seeds | control draw 20261217 (20 tasks); plan `--seed` 1 (as in both smokes) |
| Model, provider, price | `deepseek/deepseek-v4.1-flash-1214`, `Inferact vLLM`, `0.034,0.009,0.46` (smoke-2 lines; the auditor's fresh check at go time decides) |
| Caps | hard $35, report-only $20; `max_holds` 8; chunks of 5 tasks; memory floor 2,000 MB |
| Backup folder | `~/r3-work/mp-pilot-backup` (made by the driver after each step) |
| Task files | 85, 82 distinct sha256, listed in `GO-FULL-DRAFT-2026-12-19.json`; same in two scratch folders |
| Harness sha256 | `e717ac36d7963c50e0bf3245097b77ab189005b8d398651a9cb6a633768ebbb0` |

The seeds were fixed by the human on 2026-12-19, before any run and not from results (INT-T-164). The manifests pass `mp_assign.py --check`. The plan names the manifests at `~/r3-work/mp-full-manifest-b8.json` and `mp-full-manifest-b0.json`; they must stay there.
