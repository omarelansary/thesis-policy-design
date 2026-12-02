# ASKS (outside my limits; I continue with other work)

(none yet)

## A-1 (2026-11-29): SWE-chat (SALT-NLP/SWE-chat, odc-by, gated: auto)
What: accept the dataset's terms on Hugging Face so real-developer coding sessions with tool calls can be read.
Why: it is the only real-user, ordered-session source found with tool calls in the history (`D6A-01-SOURCE-LIMITS.md`).
Cheapest alternative: none needed now; its tool set is generic (small catalogue), so its value is for recurrence of tool use, not for a large-catalogue offering test. Meanwhile: ATRBench, AppWorld train/dev and Momento (text-conditioned), all synthetic.

**Update 2026-11-30:** A-1 not accepted by the human and lead; SWE-chat is treated as unavailable. Closed as "declined". If a real-user source becomes decisive later I will re-ask with the reason.

## A-2 (2026-11-30): provider and money for the bill test (D6B-01), for the human only
What: the bill test of section 3 of `D6B-01-BILL-CASE.md` needs (a) money on OpenRouter (staged: about $3 to $4 for the first stop-or-go pass, $24 for tier 1, $82 for tier 2, with reserve) and (b) a provider decision: GMICloud, pinned in the main study and group B, no longer serves MiniMax-M3 or GLM-5.3.
Why I do not decide: no money and no provider decision are within my limits (AUTH-069).
What I do meanwhile: nothing is blocked; the design stays as D6B-01 and the report states the cost and the falsifier.

## A-3 (2026-11-30): GLM-5.3 on the university API returns 403
What: from about 04:04 UTC on 2026-11-30 every call for `zai-org/GLM-5.3` returned PermissionDeniedError 403 (28 failures over 8 hours; 503s and timeouts before that). The protocol stops on 403, so the GLM half of P-A ended at 142 of 284 sessions (D6A-06).
Why I do not decide: a changed key, quota or model list is not within my limits, and I will not route around a 403 (the loop's retries after the first 403 were automatic, 27 in all; no further calls were made after I stopped it).
What I do meanwhile: report GLM as partial; DeepSeek is complete. If access returns, the loop resumes with `design/package-v5/tools/d6a_loop.sh glm zai-org/GLM-5.3 35 --reps 1`.

Update 2026-11-30 (A-3): a models.list call shows the key works and **GLM-5.3 and MiniMax are no longer listed** on the university API; listed: DeepSeek-V4.1-Flash, openai/gpt-oss-120b, google/gemma-4-26B-A4B-it and non-chat models. So the 403 is most likely a withdrawn model, not a blocked key [I]. Decision for the human: whether gpt-oss-120b (or gemma) may replace GLM as the second model; I will not use them without that word.

A-3 CLOSED 2026-11-30 by the human: DeepSeek only; no replacement for GLM-5.3 (gpt-oss-120b and gemma not used).

## A-4 (2026-12-02): P-B needs about 160 more successful requests; cap
What: P-B (D6C-02) has used 4,812 of its 5,000 requests (the charter's limit per pilot). Missing: 74 first requests and 13 second requests known, about 71 more second requests expected: about 158 successful requests, about 200 to 240 attempts at the current 20 to 33% failure rate on HTTP 429. Asking: raise the cap for this pilot to 5,250 (total used by the task would stay near 11,000 of 40,000). Why I do not decide: 5,000 per pilot is the charter's number. What I do meanwhile: the run stops itself at 5,000; if no answer, I analyse complete cells only and report the missing ones.
