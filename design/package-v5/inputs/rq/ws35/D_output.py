"""Letter D: what the output tokens are made of (thinking vs written text), for code-only, Executor, version 6; duplicate code blocks; comment share."""
import json, re, collections
ROOT = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
import glob
d = json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_steps.json'))
agg = collections.defaultdict(lambda: collections.defaultdict(float)); n = collections.Counter()
for r in d:
    k = (r['agent'], r['model']); n[k] += 1; a = agg[k]
    think = sum(s['think'] or 0 for s in r['steps']); comp = sum(s['comp'] or 0 for s in r['steps'])
    a['comp'] += comp; a['think'] += think; a['visible'] += comp - think
    if r['agent'] == 'code-only':
        p = glob.glob(ROOT + r['folder'] + '/experiments/outputs/*/tasks/%s/logs/lm_calls.jsonl' % r['task'])[0]
        for l in open(p):
            x = json.loads(l)
            txt = x['output']['choices'][0]['message'].get('content') or ''
            blocks = re.findall(r'```python\n(.*?)```', txt, re.S)
            a['blocks'] += len(blocks)
            a['dup_blocks'] += len(blocks) - len(set(b.strip() for b in blocks))
            lines = [ln for b in blocks for ln in b.split('\n') if ln.strip()]
            a['lines'] += len(lines)
            a['comment_lines'] += sum(1 for ln in lines if ln.strip().startswith('#'))
            a['chars'] += sum(len(b) for b in blocks)
            a['dup_chars'] += sum(len(b) for b in blocks) - sum(len(b) for b in set(b.strip() for b in blocks))
            a['text_outside_chars'] += len(re.sub(r'```python\n.*?```', '', txt, flags=re.S).strip())
            a['reqs'] += 1
for k in sorted(agg):
    a = agg[k]
    print(k, {x: round(v / n[k], 1) for x, v in a.items() if x in ('comp', 'think', 'visible')},
          'blocks/task', round(a['blocks'] / n[k], 1) if a['blocks'] else '', 'dup blocks/task', round(a['dup_blocks'] / n[k], 2) if a['blocks'] else '',
          'dup chars share', round(a['dup_chars'] / a['chars'], 2) if a['chars'] else '', 'comment lines share', round(a['comment_lines'] / a['lines'], 2) if a['lines'] else '',
          'code chars/task', round(a['chars'] / n[k]) if a['chars'] else '', 'text outside code chars/task', round(a['text_outside_chars'] / n[k]) if a['chars'] else '')
