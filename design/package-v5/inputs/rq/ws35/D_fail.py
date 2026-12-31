"""Letter D: classify the failures of practice runs by failed checks and by the answer given in complete_task."""
import json, re, collections, sys
d = json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_steps.json'))
ANSWER_KINDS = ('23cf851', '76f2c72')  # tasks that ask for an answer (count, total cost)
def final_call(r):
    """text of the complete_task call (code or call args) or None"""
    for s in r['steps']:
        for it in s['items']:
            code = it.get('code') or ''
            if r['agent'] == 'code-only':
                m = re.search(r'complete_task\(([^)]*)\)', code)
                if m: return m.group(1)
            elif r['agent'] == 'Executor':
                m = re.search(r'complete_task\(\{([^}]*)\}\)', code)
                if m: return m.group(1)
            else:
                if (it.get('inner') or '').endswith('complete_task'): return 'v6call'
                m = re.search(r'complete_task\(([^)]*)\)', code)
                if m: return m.group(1)
    return None
def has_answer(txt):
    return txt is not None and 'answer' in txt and not re.search(r'answer\s*[=:]\s*(None|null)', txt)
def klass(r):
    fc = [re.sub(r'\s+', ' ', x)[:40] for x in r['failed checks']]
    kind = r['task'].split('_')[0]
    am = any(x.startswith('assert answers match') for x in fc)
    others = [x for x in fc if not x.startswith('assert answers match')]
    need = kind in ANSWER_KINDS
    fcall = final_call(r)
    if am and not others and not need: return 'A: answer given, none asked, all other checks right'
    if am and others and not need: return 'B: answer given, none asked, and other checks wrong too'
    if am and need: return 'C: answer asked, answer wrong'
    return 'D: state/other checks wrong (no answer problem)'
if __name__ == '__main__':
    for ag in ('code-only', 'Executor', 'version 6'):
        for m in ('gp', 'ds', 'gl'):
            c = collections.defaultdict(list)
            for r in d:
                if r['agent'] == ag and r['model'] == m and not r['solved']:
                    c[klass(r)].append(r['task'])
            print(ag, m, 'unsolved', sum(len(v) for v in c.values()))
            for k in sorted(c): print('   ', k, len(c[k]), ' '.join(c[k]))
