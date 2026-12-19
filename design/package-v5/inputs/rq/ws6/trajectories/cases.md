58 task-passes selected by stratum (not at random); READ = read call by call with the twin arm, card = header, outcome, last calls, loop flags, failed tests and instruction (cards.py).
READ: 10; card: 48. Strata counts (a case can be in two): {'i': 11, 'iv': 29, 'v': 4, 'i-rev': 3, 'ii-up': 4, 'ii-down': 2, 'vi': 3, 'iii': 9}

| code | mechanism | cases | of which pol/pol_nocon/forcectl arm | of which a1 arm |
|---|---|---|---|---|
| L1 | catalogue-protocol failure: after tools__search the agent never reaches the tool and repeats login/credential calls (perseveration) | 12 | 1 | 11 |
| L2 | search detour: turns spent in tools__search (including the date/time tool) before or between work calls | 13 | 1 | 12 |
| L3 | bulk output: large list responses (email threads, notes, products) re-sent in every later request | 18 | 10 | 8 |
| L4 | payment-card or address id guessing and place_order retry cascade | 7 | 3 | 4 |
| L5 | text-protocol failure: final answer, status or tool call written as plain text, or empty-text turns | 9 | 4 | 5 |
| L6 | task-logic or precision error although the right tools were available (wrong selection, incomplete enumeration, stale state) | 21 | 13 | 8 |
| L7 | exposure miss inside pol: needed tool not declared, fallback to the catalogue (>= 3 searches) | 5 | 5 | 0 |
| L8 | predictor overhead material (predictor bill >= 25% of the task-pass bill) | 2 | 2 | 0 |
| L9 | same-configuration trajectory divergence (control idle or arm twin ran a different path) | 4 | 4 | 0 |
| L10 | execution-control stop | 10 | 10 | 0 |
| L11 | place_order is a correct action for the task | 6 | 2 | 4 |
| L12 | non-login identical-call loop (the same API call repeated >= 10 times) | 4 | 3 | 1 |
