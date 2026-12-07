"""Offline test of the Stage C driver with a FAKE runner (no harness, no request): order, rerun of missing tasks, halt on a stop, resume, status projection."""
import json, os, shutil, subprocess, sys
SC = "/tmp/claude-1000/s/323883559803/scratchpad/drive-test"; shutil.rmtree(SC, ignore_errors=True); os.makedirs(SC + "/runs"); os.makedirs(SC + "/phase")
fake = SC + "/fake.sh"
open(fake, "w").write('''#!/bin/bash
# fake runner: args MODELTAG --tag T --arm A --task-file F --min-interval 8 --ids ...
shift; TAG=$2; shift 2; while [ "$1" != "--ids" ]; do shift; done; shift
mkdir -p $RUNS/$TAG/trace
[ "$FAILTAG" = "$TAG" ] && [ ! -f $RUNS/.failed ] && { touch $RUNS/.failed; echo '{"task":"x","ts":"2026-12-08T10:00:00Z","status":"ok"}' >> $RUNS/$TAG/trace/calls.jsonl; echo '{"tasks":{}}' > $RUNS/$TAG/stats.json; exit 3; }
N=0; for i in "$@"; do N=$((N+1)); [ "$DROPTAG" = "$TAG" ] && [ $N -eq 2 ] && continue; echo "{\\"task\\":\\"$i\\",\\"ts\\":\\"2026-12-08T10:0$N:00Z\\",\\"status\\":\\"ok\\"}" >> $RUNS/$TAG/trace/calls.jsonl; done
python3 -c "import json,sys;json.dump({'tasks':{i:{'exception':None} for i in sys.argv[1:] if not ('$DROPTAG'=='$TAG' and i==sys.argv[2])}},open('$RUNS/$TAG/stats.json','w'))" "$@"
echo "$TAG" >> $RUNS/order.txt; exit 0
''')
os.chmod(fake, 0o755)
ph = SC + "/phase.json"; json.dump({"model": "deepseek-ai/DeepSeek-V4.1-Flash", "phase_dir": SC + "/phase", "max_processes": 1, "request_ceiling": 10700, "expires": "2026-12-11"}, open(ph, "w"))
env = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "STAGEC_RUNS": SC + "/runs", "RUNS": SC + "/runs", "STAGEC_RUNNER": fake, "E_PHASE_AUTH_FILE": ph, "FAILTAG": "scds-c1-ta-p1-c1", "DROPTAG": "scds-c1-a1-p1-c1"}
ok = True
def check(n, c, d=""):
    global ok; print(("PASS " if c else "FAIL ") + n + ("" if c else "  " + d)); ok = ok and c
cmd = [sys.executable, "-I", "design/package-v5/tools/stagec_drive.py"]
r = subprocess.run(cmd + ["run", "dsflash", "--c1"], capture_output=True, text=True, env=env)
order = open(SC + "/runs/order.txt").read().split()
check("the run halts at the first stop (rc 3) and starts nothing after it", "halted" in r.stdout and "scds-c1-ta-p1-c1" not in order and order == ["scds-c1-a1-p1-c1", "scds-c1-a1-p1-c1-r2"], r.stdout[-300:] + str(order))
check("a task missing after a run is rerun once under -r2 (the dropped task is completed)", "scds-c1-a1-p1-c1-r2" in open(SC + "/runs/order.txt").read())
r = subprocess.run(cmd + ["run", "dsflash", "--c1"], capture_output=True, text=True, env={**env, "FAILTAG": ""})
order = open(SC + "/runs/order.txt").read().split(); base = [x.replace("-r2", "") for x in order]
check("resume: a completed run is not repeated; the queue runs to its end in the planned order", "queue empty" in r.stdout and "scds-c1-ta-p1-c1-r2" in order and base.index("scds-c1-a1-p1-c1") < base.index("scds-c1-ta-p1-c1") < base.index("scds-c1-a1s-p1-c1"), r.stdout[-300:])
g = [s for s in order if s.startswith("scds-c1-") and "-p1-" in s and "k0" not in s and "a1sp" not in s and not s.endswith("-r2") and "-h-" not in s]
check("pass 1 of the four tier-one arms precedes K0 and pass 2 (group order)", base.index("scds-c1-k0-p1-c1") > max(base.index(x) for x in g) and base.index("scds-c1-a1-p2-c1") > base.index("scds-c1-k0-p1-c3"), str(order[:40]))
st = subprocess.run(cmd + ["status", "dsflash"], capture_output=True, text=True, env=env).stdout
check("status prints the projection and unplanned rules", "PROJECTION RULE" in st and "UNPLANNED RULE" in st, st[-400:])
print("ALL OK" if ok else "FAILURES"); sys.exit(0 if ok else 1)
