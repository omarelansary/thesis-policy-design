"""Offline test of the watcher with fake probe and driver commands (no request leaves the machine)."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(os.path.dirname(HERE), "stagec_watch.py")
t = tempfile.mkdtemp(); ph = os.path.join(t, "phase"); os.makedirs(ph); out = os.path.join(t, "out")
open(os.path.join(ph, "STOP-fake"), "w").write("{}"); open(os.path.join(ph, "driver.log"), "w").write("old\n")
open(os.path.join(ph, "ledger-a.jsonl"), "w").write('{"kind": "pending", "id": "x"}\n')
cnt = os.path.join(t, "cnt")
open(os.path.join(t, "probe.py"), "w").write(f'''import json,os,sys
c=int(open({cnt!r}).read()) if os.path.exists({cnt!r}) else 0; open({cnt!r},"w").write(str(c+1))
print(json.dumps({{"http": 200 if c>=2 else 429, "latency_s": 0.1, "limits": {{}}}}))
''')
open(os.path.join(t, "fakedrv.py"), "w").write(f'''import sys,time
open({os.path.join(ph, "started")!r},"w").write("1"); time.sleep(2); open({os.path.join(ph, "driver.log")!r},"a").write("driver finished: queue empty\\n")
''')
r = subprocess.run([sys.executable, "-I", W, "fm", "--interval", "1", "--until", "2099-01-01T00:00:00Z", "--phase-dir", f"fm={ph}", "--ceiling", "fm=1000", "--out", out,
                    "--probe-cmd", f"{sys.executable} {t}/probe.py", "--driver-cmd", f"{sys.executable} {t}/fakedrv.py run fm", "--pgrep", "fakedrv.py run fm"], capture_output=True, text=True, timeout=120)
log = open(os.path.join(out, "watch.log")).read(); probes = [json.loads(l)["http"] for l in open(os.path.join(out, "probes.jsonl"))]
ok = True


def chk(n, c):
    global ok
    ok &= bool(c); print("PASS" if c else "FAIL", n)


chk("two refused probes, then a passing one", probes == [429, 429, 200])
chk("stop flag cleared by the passing probe", not any(f.startswith("STOP-") for f in os.listdir(ph)))
chk("driver restarted", os.path.exists(os.path.join(ph, "started")))
chk("EVENT line for the restart", "EVENT fm: probe passed" in log)
chk("watcher exits when the queue is empty", "empty queue" in log and "watcher exits" in log)
t2 = tempfile.mkdtemp(); ph2 = os.path.join(t2, "phase"); os.makedirs(ph2); open(os.path.join(ph2, "ledger-a.jsonl"), "w").write('{"kind": "pending"}\n' * 5)
r2 = subprocess.run([sys.executable, "-I", W, "fm", "--once", "--until", "2099-01-01T00:00:00Z", "--phase-dir", f"fm={ph2}", "--ceiling", "fm=10", "--out", os.path.join(t2, "o"),
                     "--probe-cmd", f"{sys.executable} {t}/probe.py", "--pgrep", "nothing-matches-this"], capture_output=True, text=True, timeout=60)
chk("no probe and no restart within 20 attempts of the ceiling", "not restarting" in r2.stdout and not os.path.exists(os.path.join(t2, "o", "probes.jsonl")))
print("ALL OK" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
