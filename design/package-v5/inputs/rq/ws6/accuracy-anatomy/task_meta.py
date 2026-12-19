"""Ground-truth task metadata from AppWorld task data (via a run folder's data link): which models the task is
expected to change (e.g. amazon.Order => the task requires a purchase), whether there is an answer test, tests count.
Run: python3 -I task_meta.py  -> task_meta.json"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *


def main():
    rows = load()
    folder = rows[0]['folder']
    tasks = sorted({r['task'] for r in rows})
    out = {}
    for t in tasks:
        g = os.path.join(PKG, folder, 'data', 'tasks', t, 'ground_truth')
        td = json.load(open(os.path.join(g, 'test_data.json')))
        ev = open(os.path.join(g, 'evaluation.py')).read()
        reqs = [x['requirement'] for x in td]
        mc = [q for q in reqs if q.startswith('assert model changes match')]
        # some tests phrase it as 'set optional_models = ... and assert model changes match optional_models + X, Y'
        mc2 = [q for q in reqs if 'model changes match' in q]
        exp = []
        if mc:
            body = ' '.join(mc[0].replace('assert model changes match', '').split())
            body = body.split('ignoring')[0]
            exp = sorted(x.strip() for x in body.split(',') if x.strip())
        # the literal set in evaluation.py is authoritative when present
        m = re.search(r'changed_model_names,\s*"==",\s*\{(.*?)\}', ev, re.S)
        lit = sorted(re.findall(r'"([a-z_]+\.[A-Za-z]+)"', m.group(1))) if m else None
        spec = json.load(open(os.path.join(PKG, folder, 'data', 'tasks', t, 'specs.json')))
        md = json.load(open(os.path.join(g, 'metadata.json')))
        out[t] = {'expected_changed_models_docstring': exp, 'expected_changed_models_literal': lit,
                  'requires_purchase': ('amazon.Order' in (lit if lit is not None else exp)) or any(re.search(r'amazon\.Order\b(?!Item)', ' '.join(q.split('model changes match', 1)[1].split('ignoring')[0].split())) for q in mc2) or any('new amazon.Order' in q for q in reqs),
                  'n_tests': len(td), 'has_answer_test': any(q.startswith('assert answers match') for q in reqs),
                  'n_no_op_pass': sum(1 for x in td if x['label'] == 'no_op_pass'),
                  'instruction': spec['instruction'], 'difficulty': int(md['difficulty']), 'num_apps': int(md['num_apps']),
                  'num_api_calls': int(md['num_api_calls']), 'modes': md.get('mode')}
    json.dump(out, open(os.path.join(HERE, 'task_meta.json'), 'w'), indent=0)
    n = sum(1 for v in out.values() if v['requires_purchase'])
    print(len(out), 'tasks;', n, 'require a purchase (amazon.Order expected to change)')
    dis = [t for t, v in out.items() if v['expected_changed_models_literal'] is not None and v['expected_changed_models_literal'] != v['expected_changed_models_docstring']]
    print('literal vs docstring disagree:', len(dis))


main()
