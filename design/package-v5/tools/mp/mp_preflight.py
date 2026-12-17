"""Pilot P, pre-flight for audit item S5: can the seed block be placed in the final user message of EVERY train+dev task? Offline; no model, no network.
Run with the AppWorld Python (`~/r3-work/venv/bin/python mp_preflight.py`). For each task it renders AppWorld's own function-calling prompt with the
task's instruction (the same two calls as `SimplifiedFunctionCallingAgent.initialize`: `render_template`, then `load_prompt_to_chat_messages(...,
skip_system_message=True, only_body=True, end_at=1)`), takes the last message and calls `mp_surface.inject` with a dummy block, then `verify_messages`.
A task where this fails would be run by the a1 arm but fail in a seeded arm (differential attrition); the run must not start until the list is empty
or the human has seen it. Only train and dev tasks are read (mp_data.load_tasks refuses the others)."""
import argparse
import json
import os
import sys
import types

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402
import mp_surface as S  # noqa: E402

PROMPT = os.path.expanduser("~/r3-work/appworld-src/experiments/prompts/function_calling_agent/instructions.txt")
DUMMY_BLOCK = S.HEADER_DEFS.format(call="tools__call") + "\n" + json.dumps([{"type": "function", "function": {"name": "x__y"}}])


def check_task(template, instruction, render_template, load_prompt_to_chat_messages, block=None):
    user = types.SimpleNamespace(first_name="A", last_name="B", email="a@b.c", phone_number="1")
    content = render_template(template, instruction=instruction, app_descriptions="apps", main_user=user, max_steps=50)
    msgs = load_prompt_to_chat_messages(content, skip_system_message=True, only_body=True, end_at=1)
    n_in_last = msgs[-1]["content"].count(instruction) if msgs and isinstance(msgs[-1].get("content"), str) else None
    try:
        rec = S.inject(msgs, block or DUMMY_BLOCK, instruction)
        S.verify_messages(msgs, rec)
        return None, len(msgs), n_in_last
    except (ValueError, AssertionError) as e:
        return str(e), len(msgs), n_in_last


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=None)
    ap.add_argument("--prompt", default=PROMPT)
    ap.add_argument("--block-file", default=None, help="INT-T-157 add-on: use this block text (the largest m_all block of a population, from mp_blocks.py) instead of the dummy block")
    a = ap.parse_args()
    root = a.root or D.default_root()          # before AppWorld is imported: importing it sets APPWORLD_ROOT to the working directory
    from appworld.common.io import read_file
    from appworld.common.prompts import load_prompt_to_chat_messages
    from appworld.common.text import render_template
    template = read_file(a.prompt)
    tasks = D.load_tasks(root)
    block = open(a.block_file).read() if a.block_file else None
    bad, nmsgs = [], {}
    for t in sorted(tasks):
        err, n, cnt = check_task(template, tasks[t]["instr"], render_template, load_prompt_to_chat_messages, block)
        nmsgs[n] = nmsgs.get(n, 0) + 1
        if err:
            bad.append((t, err, cnt))
    print(f"block: {'the file ' + a.block_file + ' (' + str(len(block)) + ' characters)' if block else 'a dummy block'}")
    print(f"{len(tasks)} train+dev tasks checked; test-input messages per task {nmsgs}; {len(bad)} cannot take the block")
    for t, err, cnt in bad:
        print(f"  {t}: {err} (instruction occurs {cnt} times in the last message)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
