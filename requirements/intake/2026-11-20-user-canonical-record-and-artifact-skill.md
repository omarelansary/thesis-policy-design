---
type: "intake-text"
id: "INT-T-084"
authorization: "AUTH-056 (proposed canonical thesis reference and a scientific-artifact skill)"
supplied_by: "human (user), pasted message of 2026-11-20 in the lead session, after the supervision meeting of 2026-11-20"
supplied_utc: "2026-11-20 (time of day not recorded)"
form: "message"
stated_nature: "Two objectives with ownership delegated to the lead: (1) a proposed canonical reference of the thesis, built from the meeting of 2026-11-20 and the existing evidence, for the human's review before existing records change; (2) a reusable skill for creating, evaluating and improving scientific artifacts, with a way to assess it."
caveats: "Pasted by the human as one message. It names a Google Docs link to the meeting transcript and Gemini notes; that document is a separate intake (fetched and recorded on its own). Typos are kept."
body_sha256: "2adf8245fd0b126a05930d1412dc4ae5141e6552f8aeee10ca76d14fa0a81e5e"
---
<<<BEGIN-VERBATIM
## Context

I have finshed the meeting. I want you to take ownership of two related objectives:

1. Establish a trustworthy, reviewable canonical record of the thesis, incorporating what we learned from this meeting and the existing research evidence.
2. Develop a reusable skill for producing scientifically rigorous, self-explanatory research artifacts.

These are objectives, not prescribed implementation plans.

**You own the investigation, decomposition, methodology, and execution strategy.** You may redefine tasks, introduce missing work, challenge my assumptions, change terminology, or adopt a substantially different approach if the evidence supports it.

Do not treat my framing, your previous conclusions, or our existing artifacts as necessarily correct.

Equally, do not pursue complexity for its own sake or choose the easiest approach simply to finish. Choose the approach that best serves the research objectives, considering scientific validity, completeness, effort, maintainability, and risk.

I expect you to make justified decisions independently rather than repeatedly returning to me for instructions. Escalate only decisions that genuinely require my judgment, authorization, or supervisor input.

## Background: The supervision meeting

We previously developed presentation slides through multiple discussions and iterations.

I subsequently hid some slides because I considered the presentation too extensive. However, the current hidden-slide state does not reliably reconstruct what was originally hidden.

During the meeting, we had insufficient time to present even everything that remained visible.

The slides currently labled "shown to the supervisor 20 Nov 2026" represent material the supervisors did see during the meeting. The final question presented was at least communicated "Question 2 of 3 · accuracy", but the supervisors did not have time to answer it.

Do not infer what was actually presented, discussed, understood, accepted, or rejected solely from slide visibility.

The meeting was transcribed, although the transcript may contain transcription and speaker-attribution errors. Gemini also generated quick and full meeting notes.

**Transcript:**
https://docs.google.com/document/d/1A7neIS86npSfHPmFuE0nO5yYHHGbaQhOybbL14x9RKk/edit?usp=sharing (showed the slides labled shown to the supervisor 20 Nov 2026)

The meeting is particularly important because it contains Joaa's explanation of the thesis, its intended direction and scope, another supervisor's skepticism, and potentially important clarifications or challenges.

Treat these materials as evidence to investigate, not as automatically authoritative interpretations. Reconstruct the discussion carefully, using the broader project context where necessary. Preserve unresolved ambiguity rather than silently resolving it.

## Objective 1 — Establish the thesis's canonical source of truth

Our research history contains experiments, observations, decisions, abandoned directions, literature findings, supervisor feedback, assumptions, and unresolved questions.

This knowledge is distributed across documents, conversations, code, and artifacts. Some information may be outdated, contradictory, insufficiently supported, or expressed in terminology that obscures its meaning.

I want us to establish a **canonical reference that I, you, other coding agents, and supervisors can rely on when determining what the thesis is, what has been established, what remains uncertain, and what should happen next.**

This should support both scientific reasoning and practical progress tracking.

The challenge is not simply consolidating documents. It is reconstructing the actual research state.

In particular, distinguish:
- What has been empirically demonstrated from what has merely been proposed or assumed.
- What the supervisors explicitly stated from what we inferred.
- What has been decided from what remains under consideration.
- What has been implemented, tested, rejected, superseded, or not yet investigated.
- What belongs within the agreed thesis scope from what remains a potential extension.
- Which uncertainties genuinely affect subsequent decisions.

Pay particular attention to the gray areas that have repeatedly caused confusion, disagreement, or changes in direction.

Our aim should be to resolve these wherever evidence permits, expose those that remain unresolved, and prevent them from silently turning into assumptions.

For example, we previously considered describing scope across different execution horizons: individual requests, turns, sessions, multiple sessions, or multiple users. We can think of the scope or the tests as layers where layer 1 starts with Individaul request, layer 2 add turns in one sessions, layer 3 same user diffreent sessions multi turns, and layer 4 multiple users.

This is **an illustration, not a prescribed taxonomy**. Independently determine whether this is scientifically meaningful, whether these dimensions are being confused, and how the research scope should actually be represented.

The canonical reference should make it possible to understand the thesis's motivation, research questions, contribution, boundaries, scientific evidence, experimental state, outstanding decisions, and progress without reconstructing our entire conversation history.

It must also make uncertainty and evidence provenance visible, so that conflicting claims can be investigated rather than resolved through whichever document was written most recently.

You may choose a different structure, naming system, or information architecture if it provides a stronger result. There should nevertheless be one unambiguous canonical entry point, with supporting evidence traceable to its sources.

**Important:** The meeting is our latest evidence, not permission to automatically overwrite earlier findings. Where its interpretation conflicts with existing records, investigate the conflict.

### Review boundary

Before modifying existing canonical records, research plans, implementation decisions, or other established project artifacts, produce a proposed canonical reference for my review.

I want to inspect the reconstructed research state and any consequential interpretation changes before they become authoritative.

You may investigate, delegate, compare evidence, and create new review artifacts independently. This review boundary should not prevent you from doing the analysis necessary to reach a well-supported proposal.

## Objective 2 — Develop a reusable scientific-artifact authoring skill

The supervision meeting also gives us evidence about how our research is communicated.

Examine the presentation, transcript, supervisor questions, misunderstandings, requests for clarification, and the explanations that were or were not effective.

Use this evidence to investigate what our scientific artifacts need to communicate more effectively.

The objective is a **reusable skill for creating, evaluating, and improving research artifacts**, not merely a template for future slides.

It should help an agent produce artifacts that are scientifically defensible, sufficiently self-explanatory, precise about evidence and uncertainty, and appropriate for their audience and purpose.

A reader should be able to understand the relevant motivation, reasoning, methodological choices, evidence, limitations, and implications without needing access to our private discussions.

However, greater detail is not automatically better. Scientific clarity also requires selecting what matters, structuring explanations appropriately, and distinguishing essential content from supporting material.

Do not assume that every supervisor question indicates a communication failure. A question may instead reveal a genuine research gap, unresolved methodological issue, disagreement, or valid scientific challenge.

Investigate these possibilities independently.

The resulting skill should encode reusable principles and practical quality controls rather than overfit to this particular meeting, supervisor, presentation, or thesis.

Determine the appropriate implementation, instructions, validation approach, and scope of application yourself.

## Ownership and working principles

Across both objectives:

**Independent judgment:** Treat previous work, my explanations, your own earlier conclusions, and existing terminology as revisable. Do not preserve an interpretation merely because we have invested effort in it.

**Evidence over narrative:** Do not construct a coherent story by smoothing over contradictions. Separate documented facts, interpretations, hypotheses, and unresolved questions.

**Scientific rigor:** Evaluate not only whether something is clearly communicated, but also whether the underlying claim, method, comparison, or conclusion is defensible.

**Proportional investigation:** Go deeper where uncertainty could materially change the thesis direction or conclusions. Avoid exhaustive investigation of low-impact details merely for completeness.

**Intelligent delegation:** Use independent agents or parallel investigations where they improve reliability or efficiency. Maintain clear ownership of integration, verification, and final judgments.

**No artificial task boundaries:** The two objectives may depend on other work that I have not identified. Discover and address those dependencies. If another decomposition is superior, use it.

**Progress with accountability:** Maintain traceability between evidence, conclusions, decisions, and remaining work. A canonical reference should remain useful as research progresses, not become another static report.

**No premature authority:** Never promote a speculative interpretation, unverified reconstruction, or proposed direction into an established thesis decision.

## Expected outcome

I want two usable results:

1. **A proposed canonical thesis reference**, supported by traceable evidence and a meaningful view of progress, uncertainties, decisions, and outstanding work. It must be suitable for my review before existing records are changed.
2. **A reusable scientific-artifact authoring skill**, informed by the meeting but generalizable beyond it, with a way to assess whether it actually improves artifact quality.

You are responsible for determining the necessary intermediate work and the most effective route to these outcomes.

Do not merely execute the steps I happened to describe. Investigate whether they are the right steps.

Most importantly, **take ownership of achieving the objectives, not of defending the assumptions embedded in this request.**
END-VERBATIM>>>
