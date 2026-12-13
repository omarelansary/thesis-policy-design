---
type: "intake-text"
id: "INT-T-134"
authorization: "AUTH-079"
supplied_by: "human (user), answers to AskUserQuestion in the lead session"
supplied_utc: "2026-12-13"
form: "structured answers (the option labels chosen), recorded by the lead"
stated_nature: "Approves phase A of the live request and the sqlmodel pin (Option B); defers the held-out size to after the pilot."
caveats: "Option labels as shown to the human; the question texts are in the live request document."
body_sha256: "2b7ef5257d0fc0d06fc1d31745e70017eafc8fccee5c23a20ba7e046a65225ec"
---
<<<BEGIN-VERBATIM
Answers of the human to the lead's three questions on the consolidated live request (design/package-v5/inputs/rq/LIVE-REQUEST-2026-12-13.md), 2026-12-13:
1. Part A (development pilot on 30 train tasks, university API, about 1,300 DeepSeek and 2,700 gpt-oss requests, ceilings 2,000 and 3,700): "Approve pilot".
2. Part B (held-out size): "Decide after pilot".
3. Environment (sqlmodel): "Pin 0.0.44 (Recommended)", i.e. install sqlmodel==0.0.44 into ~/r3-work/venv, check with zero model requests that orders work, rerun the 147 offline checks, revert to 0.0.48 and run as is if anything fails.
END-VERBATIM>>>
