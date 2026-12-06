# Local session logging: exact installation and verification, for you to run (lead, 2026-12-06; revision 2 after INT-T-120: D6's two refinements are integrated and verified; INT-T-118 item 7; D-C of INT-T-109)

**What changed in revision 2.** The logger and receiver are now D6's round-4 versions merged into this branch (`v5-roadmap`): a log directory that **already exists** keeps its permissions (only a directory the script creates is set to 0700) and the log file is always set to 0600, also when it existed before. The logger hash in step 1 changed accordingly. Step 3 now tests all five event types. Verified by the lead in scratch on 2026-12-06: both self-tests and the checker's self-test pass; five fake events (one of each type, carrying secret text in every field) wrote five lines with no secret in them; events outside the folder list, events without a working directory and runs without `D6R3_ROOTS` wrote nothing; a new directory came out `drwx------`, files `-rw-------`; a pre-existing 0755 directory stayed 0755.

**What this does.** A small Python script runs after each tool use (and at session start, instructions load, compaction and session end) in Claude Code, **only for sessions whose working directory is inside the folders you list**. It writes one line of event name, salted hashes, byte sizes and times. It never writes prompts, answers, commands, file contents, file names, folder names or tool names of MCP servers. The log stays on your machine, outside every repository, readable only by you. The lead has **not** touched your settings or started anything; every step below is yours. Each step has a check; stop at the first check that does not match and tell the lead what you saw.

**What it cannot tell.** Nothing about accuracy or task success; one participant (you); no catalogue size (that needs the optional receiver, not covered here). It cannot be backfilled: logging starts when you finish step 6.

## Step 0. Choose the folders (your decision)
The example list is this workspace, the D6 worktree and the experiment folder. Edit it if you want fewer or more. Anything outside the list writes nothing.
```
/home/omar/Documents/thesis-policy-design
/home/omar/Documents/thesis-v5-audit
/home/omar/Documents/thesis-d6
/home/omar/r3-work
```
(Paths are separated by `:` in one string in step 4.)

## Step 1. Put a private copy of the two scripts where no agent edits them
The hook runs on every tool use, so it should not live in a repository branch that changes. Run (one command at a time):
```
mkdir -p ~/.claude-thesis-bin && chmod 700 ~/.claude-thesis-bin
cp /home/omar/Documents/thesis-policy-design/design/package-v5/tools/d6r3_hook_logger.py ~/.claude-thesis-bin/
cp /home/omar/Documents/thesis-policy-design/design/package-v5/tools/d6r3_log_check.py ~/.claude-thesis-bin/
chmod 500 ~/.claude-thesis-bin/*.py
sha256sum ~/.claude-thesis-bin/*.py
```
**Check:** the two hashes begin `34f21a72336562fe...` (logger, revision 2) and `4a228d7d2cd59e18...` (checker). (Revision 1 of this text had `8f817f5c...` for the logger: that was the lead's earlier version, not D6's.) If the first characters differ, someone changed the file: do not continue; ask the lead to read the diff.

## Step 2. Self-tests (nothing is written to your home)
```
python3 -I ~/.claude-thesis-bin/d6r3_hook_logger.py --selftest
python3 -I ~/.claude-thesis-bin/d6r3_log_check.py --selftest
ls -d ~/.claude-thesis-log
```
(The `ls` should say **No such file or directory**: the script then creates the folder with owner-only permissions. If it exists already, run `chmod 700 ~/.claude-thesis-log`.)
**Check:** the first prints `selftest ok:` followed by one JSON line; the second prints `selftest ok`.

## Step 3. Dry run with a fake event (writes to a throw-away folder)
```
mkdir -p /tmp/lg-dry/root
for ev in SessionStart InstructionsLoaded PostToolUse PreCompact SessionEnd; do echo '{"hook_event_name":"'$ev'","session_id":"SECRETSESSION","cwd":"/tmp/lg-dry/root","tool_name":"Read","tool_input":{"file_path":"/secret/file"},"tool_response":"TOPSECRET","prompt":"PRIVATE"}' | D6R3_ROOTS=/tmp/lg-dry/root D6R3_LOG=/tmp/lg-dry/out/hooks.jsonl python3 -I ~/.claude-thesis-bin/d6r3_hook_logger.py; done
echo '{"hook_event_name":"PostToolUse","session_id":"S2","cwd":"/tmp","tool_name":"Read"}' | D6R3_ROOTS=/tmp/lg-dry/root D6R3_LOG=/tmp/lg-dry/out/hooks.jsonl python3 -I ~/.claude-thesis-bin/d6r3_hook_logger.py
echo '{"hook_event_name":"PreCompact","session_id":"S3"}' | D6R3_ROOTS=/tmp/lg-dry/root D6R3_LOG=/tmp/lg-dry/out/hooks.jsonl python3 -I ~/.claude-thesis-bin/d6r3_hook_logger.py
wc -l < /tmp/lg-dry/out/hooks.jsonl
cut -c1-160 /tmp/lg-dry/out/hooks.jsonl
python3 -I ~/.claude-thesis-bin/d6r3_log_check.py /tmp/lg-dry/out/hooks.jsonl
grep -cE "SECRET|PRIVATE|secret" /tmp/lg-dry/out/hooks.jsonl
ls -ld /tmp/lg-dry/out /tmp/lg-dry/out/*
```
**Check:** `wc -l` prints **5** (the event outside the folder and the one without a working directory are dropped): one line each for `SessionStart`, `InstructionsLoaded`, `PostToolUse`, `PreCompact`, `SessionEnd`, with hashes, byte sizes and the built-in tool name `Read`, and none of `SECRETSESSION`, `/secret`, `TOPSECRET`, `PRIVATE`; the checker prints three `PASS` lines; `grep -c` prints `0`; the folder shows `drwx------` and the files `-rw-------`. Then `rm -r /tmp/lg-dry`.

## Step 4. Add the hooks to your user settings
First back up and look at what is there:
```
cp ~/.claude/settings.json ~/.claude/settings.json.bak-$(date +%F)
cat ~/.claude/settings.json
```
Your file currently has no `"hooks"` key (the lead only read the key names). Add one at the top level, next to your other keys (mind the comma). Replace the folder list in `D6R3_ROOTS` with your step 0 choice (same string five times):
```
"hooks": {
  "PostToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "D6R3_ROOTS=/home/omar/Documents/thesis-policy-design:/home/omar/Documents/thesis-v5-audit:/home/omar/Documents/thesis-d6:/home/omar/r3-work D6R3_LOG=/home/omar/.claude-thesis-log/hooks.jsonl python3 -I /home/omar/.claude-thesis-bin/d6r3_hook_logger.py"}]}],
  "SessionStart": [{"hooks": [{"type": "command", "command": "D6R3_ROOTS=/home/omar/Documents/thesis-policy-design:/home/omar/Documents/thesis-v5-audit:/home/omar/Documents/thesis-d6:/home/omar/r3-work D6R3_LOG=/home/omar/.claude-thesis-log/hooks.jsonl python3 -I /home/omar/.claude-thesis-bin/d6r3_hook_logger.py"}]}],
  "InstructionsLoaded": [{"hooks": [{"type": "command", "command": "D6R3_ROOTS=/home/omar/Documents/thesis-policy-design:/home/omar/Documents/thesis-v5-audit:/home/omar/Documents/thesis-d6:/home/omar/r3-work D6R3_LOG=/home/omar/.claude-thesis-log/hooks.jsonl python3 -I /home/omar/.claude-thesis-bin/d6r3_hook_logger.py"}]}],
  "PreCompact": [{"hooks": [{"type": "command", "command": "D6R3_ROOTS=/home/omar/Documents/thesis-policy-design:/home/omar/Documents/thesis-v5-audit:/home/omar/Documents/thesis-d6:/home/omar/r3-work D6R3_LOG=/home/omar/.claude-thesis-log/hooks.jsonl python3 -I /home/omar/.claude-thesis-bin/d6r3_hook_logger.py"}]}],
  "SessionEnd": [{"hooks": [{"type": "command", "command": "D6R3_ROOTS=/home/omar/Documents/thesis-policy-design:/home/omar/Documents/thesis-v5-audit:/home/omar/Documents/thesis-d6:/home/omar/r3-work D6R3_LOG=/home/omar/.claude-thesis-log/hooks.jsonl python3 -I /home/omar/.claude-thesis-bin/d6r3_hook_logger.py"}]}]
}
```
The script is quick and always exits 0, so it cannot block or slow a session; the D6 sketch's `"async": true` is left out on purpose because the lead could not confirm that the field exists in your Claude Code version. The five event names come from D6's reading of the hooks page on 2026-12-05 and were **not re-read by the lead**; if your version rejects one, you will see a settings warning in step 5.
**Check:** `python3 -c "import json;print(list(json.load(open('/home/omar/.claude/settings.json'))['hooks']))"` prints the five names (this also proves the file is still valid JSON).

## Step 5. See that Claude Code accepts them
Start a new Claude Code session in `/home/omar/Documents/thesis-policy-design` and type `/hooks`.
**Check:** the five events are listed with the command. A settings error or an unknown event name appears at start or in `/hooks`: if so, remove that one entry and tell the lead.

## Step 6. First real session and the content check
In that session, run something harmless (for example ask it to list the files of a folder), then end the session. Then:
```
ls -ld ~/.claude-thesis-log ~/.claude-thesis-log/*
wc -l ~/.claude-thesis-log/hooks.jsonl
head -n 10 ~/.claude-thesis-log/hooks.jsonl
python3 -I ~/.claude-thesis-bin/d6r3_log_check.py
```
**Check:** the folder is `drwx------`, the files `-rw-------`; the lines contain only event names, 16-character hashes, byte sizes, times and built-in tool names (`Bash`, `Read`, ...); the checker prints `PASS` lines and no `FAIL`. **Also check that the two event types the recovery evidence needs appear** (D6's advice: an event whose payload has no working directory is dropped silently): after a session that ran `/compact` (or when one compacts by itself), `grep -c SessionStart ~/.claude-thesis-log/hooks.jsonl` and `grep -c PreCompact ~/.claude-thesis-log/hooks.jsonl` should each be at least 1. If one stays 0 after a full session, tell the lead; the other events still work.
**Read the ten lines yourself** and confirm that you recognise nothing about your work in them. If you see any word of your work, a path, a file name or a command: stop, run step 9, and tell the lead the line number only (do not paste the line).

## Step 7. Check that other folders write nothing
Open Claude Code in a folder that is not on the list (for example `~`), run a harmless command, end it. Run `wc -l ~/.claude-thesis-log/hooks.jsonl` again.
**Check:** the number of lines did not grow from that session.

## Step 8. Keep it out of git and name your decision date
The log is under your home folder, outside every repository. Write the start date (today if all checks passed) in `ops/OPEN-TASKS.md` or tell the lead; it enters the record as the start of the n = 1 log.

## Step 9. Switch it off or undo it
```
cp ~/.claude/settings.json.bak-<the date you made> ~/.claude/settings.json      (restores the settings)
rm -r ~/.claude-thesis-log                                                      (deletes the log and its salt: hashes can then never be linked again)
```
Removing only the `"hooks"` key also stops logging; deleting the salt makes old hashes unlinkable.

## What the lead will do with the log, and not do
Only aggregates (counts, gaps between events, cache-expiry events, recurrence of hashed tools and projects) go into any report; no line is copied into the repository; D6 reads the log only if you give it an aggregate file. The optional outcome label, rotation and the OpenTelemetry receiver are not part of this installation.
