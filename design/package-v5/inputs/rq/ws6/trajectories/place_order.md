| model | arm | n | req.order tasks | attempted (calls>0) among required | attempted among NOT required | orders placed among not required | direct-flag (frozen) | flag among required | flag among not required | attempt, never routed direct (via tools__call) |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek | a1 | 416 | 135 | 115 (85%) | 0 of 281 (0.0%) | 0 | 0 | 0 | 0 | 115 |
| deepseek | pol_nocon | 415 | 135 | 124 (92%) | 0 of 280 (0.0%) | 0 | 96 | 96 | 0 | 28 |
| deepseek | pol | 412 | 133 | 117 (88%) | 0 of 279 (0.0%) | 0 | 92 | 92 | 0 | 25 |
| deepseek | pol_noexp | 60 | 21 | 20 (95%) | 0 of 39 (0.0%) | 0 | 0 | 0 | 0 | 20 |
| gptoss | a1 | 417 | 135 | 119 (88%) | 0 of 282 (0.0%) | 0 | 20 | 20 | 0 | 99 |
| gptoss | pol | 417 | 135 | 128 (95%) | 0 of 282 (0.0%) | 0 | 128 | 128 | 0 | 0 |
| gptoss | pol_forcectl | 60 | 21 | 20 (95%) | 0 of 39 (0.0%) | 0 | 20 | 20 | 0 | 0 |
| glm | a1 | 417 | 135 | 49 (36%) | 0 of 282 (0.0%) | 0 | 0 | 0 | 0 | 49 |
| glm | pol | 417 | 135 | 131 (97%) | 0 of 282 (0.0%) | 0 | 113 | 113 | 0 | 18 |
| glm | pol_forcectl | 60 | 21 | 20 (95%) | 0 of 39 (0.0%) | 0 | 20 | 20 | 0 | 0 |

| model | arm | required tasks | order placed (any success) | placed and task success | no attempt and task success |
|---|---|---|---|---|---|
| deepseek | a1 | 135 | 115 (85%) | 106/115 | 0/20 |
| deepseek | pol_nocon | 135 | 124 (92%) | 110/124 | 0/11 |
| deepseek | pol | 133 | 117 (88%) | 106/117 | 0/16 |
| gptoss | a1 | 135 | 92 (68%) | 25/92 | 0/16 |
| gptoss | pol | 135 | 83 (61%) | 24/83 | 0/7 |
| gptoss | pol_forcectl | 21 | 12 (57%) | 1/12 | 0/1 |
| glm | a1 | 135 | 49 (36%) | 25/49 | 0/86 |
| glm | pol | 135 | 131 (97%) | 88/131 | 0/4 |
| glm | pol_forcectl | 21 | 20 (95%) | 15/20 | 0/1 |

Frozen E7 exclusion set = tasks where place_order was a DIRECT call in either arm of the pair. Share of the excluded tasks that need an order vs share of kept:

- deepseek pol/a1: matched 411; excluded 92 (of which require an order 92; a1 attempted place_order anyway in 85); kept 319 (require order 41; a1 attempted in 29, pol attempted in 25); required-order tasks in total 133
- gptoss pol/a1: matched 417; excluded 129 (of which require an order 129; a1 attempted place_order anyway in 116); kept 288 (require order 6; a1 attempted in 3, pol attempted in 0); required-order tasks in total 135
- glm pol/a1: matched 417; excluded 113 (of which require an order 113; a1 attempted place_order anyway in 40); kept 304 (require order 22; a1 attempted in 9, pol attempted in 18); required-order tasks in total 135
