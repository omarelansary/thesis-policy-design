| model | arm | n | tasks with a run >= 4 | share | login runs | api runs (error) | api runs (success) | search runs | other | mean turns in run (tasks with a run) | success when run present | success when none |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek | a1 | 416 | 0 | 0.000 | 0 | 0 | 0 | 0 | 0 | 0.0 | 0/0 | 331/416 |
| deepseek | pol_nocon | 415 | 0 | 0.000 | 0 | 0 | 0 | 0 | 0 | 0.0 | 0/0 | 339/415 |
| deepseek | pol | 412 | 1 | 0.002 | 1 | 0 | 0 | 0 | 0 | 5.0 | 0/1 | 341/411 |
| deepseek | pol_noexp | 60 | 0 | 0.000 | 0 | 0 | 0 | 0 | 0 | 0.0 | 0/0 | 50/60 |
| gptoss | a1 | 417 | 6 | 0.014 | 0 | 0 | 1 | 3 | 2 | 5.5 | 3/6 | 129/411 |
| gptoss | pol | 417 | 0 | 0.000 | 0 | 0 | 0 | 0 | 0 | 0.0 | 0/0 | 164/417 |
| gptoss | pol_forcectl | 60 | 0 | 0.000 | 0 | 0 | 0 | 0 | 0 | 0.0 | 0/0 | 21/60 |
| glm | a1 | 417 | 250 | 0.600 | 263 | 0 | 0 | 5 | 0 | 42.5 | 14/250 | 134/167 |
| glm | pol | 417 | 24 | 0.058 | 14 | 0 | 11 | 0 | 0 | 29.8 | 6/24 | 320/393 |
| glm | pol_forcectl | 60 | 5 | 0.083 | 5 | 0 | 0 | 0 | 0 | 36.0 | 0/5 | 48/55 |

Previous-turn class at the start of login runs (turn type just before the loop begins):

- glm a1: {'search': 189, 'login': 59, 'supervisor': 12, 'api': 2, 'empty': 1}
- glm pol: {'search': 9, 'api': 3, 'login': 2}
- deepseek pol: {'api': 1}

Looped call names (top, all arms): 
- glm a1: [('phone__login', 105), ('amazon__login', 60), ('gmail__login', 55), ('simple_note__login', 15), ('file_system__login', 13), ('spotify__login', 8)]
- glm pol: [('gmail__login', 7), ('file_system__login', 4), ('phone__login', 3), ('amazon__add_product_to_cart', 2), ('amazon__show_cart', 2), ('gmail__show_email', 2)]
- gptoss a1: [('print(\'[{"function": {"descrip', 3), ("print('error: arguments must b", 2), ('amazon__add_product_to_cart', 1)]
- gptoss pol: []
- deepseek a1: []
- deepseek pol: [('amazon__login', 1)]
