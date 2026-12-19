"""Per task-pass trajectory features from events.jsonl, environment_io.md and calls.jsonl.
Offline, stdlib only. Run:  python3 -I extract_features.py   (writes features.jsonl in this folder)
"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

SPLIT = re.compile(r'^### Environment Interaction (\S+)\n-+\n', re.M)
BLK = re.compile(r'```python\n(.*?)\n```\n\n```\n(.*?)\n```', re.S)


def parse_env(path):
    try:
        t = open(path, errors='replace').read()
    except Exception:
        return None
    parts = SPLIT.split(t)
    out = []
    for i in range(1, len(parts) - 1, 2):
        m = BLK.search(parts[i + 1])
        if m:
            out.append((parts[i], m.group(1).strip(), m.group(2)))
    return out


def err_kind(outp):
    """classify an environment output"""
    if outp.startswith('error: ') and 'is not a direct tool' in outp[:200]:
        return 'not_direct_tool'
    if outp.startswith('error:'):
        return 'wrapper_error'
    if 'Execution failed' in outp[:60]:
        m = re.search(r'Response status code is (\d+)', outp)
        if m:
            return 'http_' + m.group(1)
        if 'Exception:' in outp:
            return 'exception_other'
        return 'exec_failed'
    return None


events_cache = {}


def events_for(folder):
    if folder not in events_cache:
        d = collections.defaultdict(list)
        try:
            for l in open(os.path.join(PKG, folder, 'events.jsonl')):
                e = json.loads(l)
                d[e['task']].append(e)
        except Exception:
            pass
        events_cache.clear()
        events_cache[folder] = d
    return events_cache[folder]


def main():
    rows = load()
    calls = collections.defaultdict(list)
    for c in load_calls():
        calls[(c['model'], c['arm'], c['task'])].append(c)
    out = open(os.path.join(HERE, 'features.jsonl'), 'w')
    rows.sort(key=lambda r: r['folder'])
    for r in rows:
        f = {'model': r['model'], 'arm': r['arm'], 'task': r['task']}
        ev = events_for(r['folder']).get(r['task'], [])
        bn = os.path.basename(r['folder'])
        env = parse_env(os.path.join(PKG, r['folder'], 'experiments', 'outputs', bn, 'tasks', r['task'], 'logs', 'environment_io.md'))
        # ---- events
        cl = [e for e in ev if e['type'] == 'call']
        rs = [e for e in ev if e['type'] == 'result']
        f['ev_calls'] = len(cl)
        f['ev_results'] = len(rs)
        inner = [e.get('inner') or e['name'] for e in cl if e.get('route') in ('run', 'call_tool', 'direct', None) or True]
        f['routes'] = dict(collections.Counter(e.get('route') for e in cl))
        po = [e for e in cl if (e.get('inner') or '') == 'amazon__place_order' or e['name'] == 'amazon__place_order']
        f['po_calls_ev'] = len(po)
        # pair results with calls per step in order
        bystep = collections.defaultdict(lambda: ([], []))
        for e in cl: bystep[e['step']][0].append(e)
        for e in rs: bystep[e['step']][1].append(e)
        err_steps = 0
        steps_with_calls = 0
        po_err = 0
        n_res_err = 0
        for s, (cc, rr) in bystep.items():
            if rr:
                steps_with_calls += 1
                errs = [x.get('error') for x in rr]
                n_res_err += sum(1 for x in errs if x)
                if all(errs):
                    err_steps += 1
            for c_, r_ in zip(cc, rr):
                if ((c_.get('inner') or c_['name']) == 'amazon__place_order') and r_.get('error'):
                    po_err += 1
        f['po_err_ev'] = po_err
        f['res_errors_ev'] = n_res_err
        f['all_error_steps_ev'] = err_steps
        names = [e.get('inner') or e['name'] for e in cl]
        f['n_distinct_names'] = len(set(names))
        # longest run of the same inner name
        best = cur = 0
        prev = None
        for n in names:
            cur = cur + 1 if n == prev else 1
            prev = n
            best = max(best, cur)
        f['max_run_same_name'] = best
        f['login_calls'] = sum(1 for n in names if n.endswith('__login'))
        f['complete_calls'] = sum(1 for n in names if n == 'supervisor__complete_task')
        f['wrapper_calls'] = sum(1 for e in cl if e['name'] == 'tools__call')
        f['n_search_calls'] = sum(1 for e in cl if e.get('route') == 'search')
        # ---- environment_io
        if env is not None:
            codes = [c for _, c, _ in env]
            # drop schema-print interactions (outputs of tools__search) from loop statistics
            real = [(i, c, o) for i, c, o in env if not c.startswith("print('[{\"function\"")]
            rc = [c for _, c, _ in real]
            cnt = collections.Counter(rc)
            f['env_n'] = len(env)
            f['env_real_n'] = len(rc)
            f['env_unique'] = len(cnt)
            f['env_max_dup'] = max(cnt.values()) if cnt else 0
            f['env_dup_frac'] = round((len(rc) - len(cnt)) / len(rc), 3) if rc else 0
            top = cnt.most_common(1)
            f['env_top_dup_code'] = top[0][0][:120] if top else None
            kinds = collections.Counter(k for k in (err_kind(o) for _, _, o in real) if k)
            f['env_err_kinds'] = dict(kinds)
            f['env_err_n'] = sum(kinds.values())
            # identical consecutive code
            bc = cc = 0
            pv = None
            for c in rc:
                cc = cc + 1 if c == pv else 1
                pv = c
                bc = max(bc, cc)
            f['env_max_consec_dup'] = bc
            last = env[-1]
            f['env_last_code'] = last[1][:300]
            f['env_last_out'] = last[2][:200]
        else:
            f['env_n'] = None
        # ---- calls.jsonl (requests)
        cs = sorted(calls.get((r['model'], r['arm'], r['task']), []), key=lambda c: c['i'])
        f['req_n'] = len(cs)
        f['req_err'] = sum(1 for c in cs if c['status'] != 'ok')
        ok = [c for c in cs if c['status'] == 'ok']
        f['req_text_only'] = sum(1 for c in ok if not c['n_tool_calls'] and c['n_tools'])
        f['req_len_finish'] = sum(1 for c in ok if c['finish'] == 'length')
        f['req_mean_prompt'] = round(sum(c['prompt'] for c in ok) / len(ok), 1) if ok else None
        f['req_mean_ntools'] = round(sum(c['n_tools'] for c in ok) / len(ok), 2) if ok else None
        f['req_last_prompt'] = ok[-1]['prompt'] if ok else None
        f['req_sum_completion'] = sum(c['completion'] or 0 for c in ok)
        f['req_sum_reasoning'] = sum(c['reasoning'] or 0 for c in ok)
        # successive timestamp gaps are not used (timing is handled in other workstreams)
        out.write(json.dumps(f) + '\n')
    out.close()


if __name__ == '__main__':
    main()
