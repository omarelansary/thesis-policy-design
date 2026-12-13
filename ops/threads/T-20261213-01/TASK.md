# T-20261213-01: RQ programme workstreams WS1 to WS5 (AUTH-078, INT-T-133, WD-158, WD-159)
- **Scope and briefs:** `design/package-v5/inputs/rq/PROGRAMME-2026-12-13.md` (sections 3 and 4) and `design/package-v5/inputs/rq/AGENT-RULES-COMMON.md`; each agent's spawn prompt holds its goal and deliverables.
- **Agents:** five general-purpose agents (WS1 execution and runaway control, WS2 initial exposure, WS3 condition-dependent configuration, WS4 evaluation design and statistics, WS5 harness and infrastructure). Write areas: the `general-purpose` entry of `config/ownership.json` (approved by the human 2026-12-13), each agent its own workstream paths.
- **Evidence allowed:** stored runs and notes of the programme; documentation reading only where a brief allows; no model request; no held-out task contents.
- **Messages:** the lead's unblocking and decision messages to the agents; agents do not message each other (final reports come through hand-back). Cap 12 (`config/limits.json`).
- **Escalation:** anything touching the margin, scope, environment changes or live requests goes to the lead, who presents it to the human.
- **Stop condition:** every workstream has handed back its deliverables or a blocker; the lead integrates and writes SUMMARY.md.
