| model | arm | text-only turns | give-up / fail text | announces done, no complete_task call | empty | question | other |
|---|---|---|---|---|---|---|---|
| deepseek | a1 | 10 | 0 | 0 | 10 | 0 | 0 |
| deepseek | pol | 10 | 0 | 0 | 10 | 0 | 0 |
| deepseek | pol_nocon | 10 | 0 | 0 | 10 | 0 | 0 |
| glm | a1 | 30 | 0 | 0 | 1 | 0 | 29 |
| glm | pol | 36 | 0 | 0 | 2 | 0 | 34 |
| gptoss | a1 | 395 | 116 | 194 | 44 | 0 | 41 |
| gptoss | pol | 281 | 75 | 137 | 38 | 0 | 31 |
| gptoss | pol_forcectl | 24 | 4 | 12 | 4 | 0 | 4 |

Examples (task, agent turn, first 160 chars):
- deepseek/a1 empty_text: ('c8f5f44_1', 48, '')
- deepseek/pol empty_text: ('c8f5f44_2', 39, '')
- deepseek/pol_nocon empty_text: ('f6936d4_2', 41, '')
- glm/a1 empty_text: ('a676f2a_3', 9, '')
- glm/a1 other_text: ('30e8586_2', 18, '<invoke name="tools__call"> <parameter name="name">amazon__add_address</parameter> <parameter name="arguments">{"access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6Ikp')
- glm/pol empty_text: ('92fe421_1', 4, '')
- glm/pol other_text: ('4441ee9_3', 4, ' Tool call: phone__get_current_date_and_time with arguments {}.  Tool call: gmail__show_inbox_threads with arguments {"access_token": "eyJhbGciOiJIUzI1NiIsInR5c')
- gptoss/a1 announces_done_without_complete_task: ('a8f302f_1', 29, '{   "status": "success" }')
- gptoss/a1 empty_text: ('ec655df_2', 11, '')
- gptoss/a1 give_up_or_fail_text: ('9871968_2', 44, '{   "status": "fail" }')
- gptoss/a1 other_text: ('3650990_3', 18, '{   "answer": "no" }')
- gptoss/pol announces_done_without_complete_task: ('a8f302f_2', 38, '{   "message": "Marked the active task complete." }')
- gptoss/pol empty_text: ('7d26579_1', 32, '')
- gptoss/pol give_up_or_fail_text: ('9871968_3', 48, '{   "status": "fail" }')
- gptoss/pol other_text: ('3650990_1', 5, 'no')
- gptoss/pol_forcectl announces_done_without_complete_task: ('1b988ac_1', 27, 'Task completed.')
- gptoss/pol_forcectl empty_text: ('a8f302f_1', 10, '')
- gptoss/pol_forcectl give_up_or_fail_text: ('1b988ac_1', 17, 'I’m unable to locate the draft you mentioned. The Gmail API available to me only lets me view, update, or send an existing draft when I know its ID, but there’s')
- gptoss/pol_forcectl other_text: ('3650990_2', 7, '{   "answer": "no" }')
