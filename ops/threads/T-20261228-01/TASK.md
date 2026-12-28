# T-20261228-01: reading papers whole, to position the contributions (AUTH-113, INT-T-240)
- **Scope:** `design/package-v5/inputs/rq/literature/POSITIONING-2026-12-28.md`. Eight general-purpose agents, each its own group of papers; one of them reads vendor reports on the web.
- **Write area:** `design/package-v5/inputs/rq/ws22/notes/` (inside the `general-purpose` entry of `config/ownership.json`). The first brief named the scratch folder, which the guard refuses for these agents.
- **Messages:** only from the lead, to name the right folder; agents do not message each other. Cap 12.
- **Stop condition:** every agent has handed back its notes; the lead checks the quotations by program, then writes SUMMARY.md and removes ACTIVE.json.
