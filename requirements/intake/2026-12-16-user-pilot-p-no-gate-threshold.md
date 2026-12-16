---
type: "intake-text"
id: "INT-T-154"
authorization: "AUTH-082"
supplied_by: "human (user), chat messages in the lead session"
supplied_utc: "2026-12-16"
form: "two chat messages, verbatim (typos kept), with the lead's recommendation they answer"
stated_nature: "Design decision for pilot P: no gate threshold among the primary arms; m_own is the primary memory arm; the gate is a secondary optional arm and an offline sweep only."
caveats: "The recommendation text was written by the lead; the human agreed to it. It decides the theta part of audit item S4 only; the store gate definition (which A1 sessions enter the store) and S6 stay open."
body_sha256: "bb6dea84f44bfb04c3cb3b0bae4480355e6db1cbaa34ccf1f8689da675e2f1e0"
---
<<<BEGIN-VERBATIM
Human (2026-12-16): "Do weneed to define threshholds ? I mean our work is mainly dynamic !"
Lead's answer, recommendation part (as given in the session):
"Ways to avoid a hand-picked constant
- (a) Make m_own the main memory arm and drop the gate, or keep it only as a side analysis. There is then no threshold at all, and the comparison is memory vs. A1 vs. the placebo that draws on other users' tools.
- (b) Use a gate that sets itself from the data, for example "seed a tool the user used in most of their earlier sessions, but only once they have at least 2." This is still a rule, but it doesn't pretend to be a tuned number.
- (c) Keep θ as an offline sweep. The simulator can report results across all θ values at no cost, while the live run uses one setting named in advance.
I'd recommend (a), with (c) for the offline side. It fits your "dynamic" view, removes the S4 question entirely, and adds no cost. The plan's 0.35 gate adds little, because it barely filters anything."
Human (2026-12-16): "i agree on your recommendqationb"
END-VERBATIM>>>
