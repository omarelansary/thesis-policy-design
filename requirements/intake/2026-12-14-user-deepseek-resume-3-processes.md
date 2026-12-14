---
type: "intake-text"
id: "INT-T-141"
authorization: "AUTH-081 (operational decision within it)"
supplied_by: "human (user), answer to AskUserQuestion in the lead session"
supplied_utc: "2026-12-14"
form: "structured answer (the option chosen, with its description), recorded by the lead"
stated_nature: "DeepSeek resumes with 3 processes at 16 s spacing; short-retry 429s routine; three within an hour stop DeepSeek for the human."
caveats: "none"
body_sha256: "5a04b29b994ac506b2c974e9a4f0fbd91f82e3a9b3ff27161519f97ff014322c"
---
<<<BEGIN-VERBATIM
Answer of the human to the lead's question after DeepSeek's third 429 in phase B (diagnosis: output-token bursts; 5 s retry-after; not the request rate), 2026-12-14:
"Resume, 3 processes (Recommended)": resume DeepSeek at 16 s spacing with 3 processes; short-retry 429s are handled routinely (2-min wait, resume); if 3 occur within one hour, DeepSeek stops again for the human.
END-VERBATIM>>>
