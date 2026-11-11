"""Zero-model local attempt to exercise AppWorld issue #229 ("sqlmodel>=0.0.45 rejects naive datetimes: every amazon place_order fails") in the CURRENT
environment (~/r3-work/venv: sqlmodel 0.0.48, appworld 0.2.0.dev0): for up to SCAN train/dev tasks (default 40), log in to the amazon app as the supervisor,
add a product to the cart and call place_order through AppWorld's own API inside a throwaway world (experiment name stage0-issue-229-check, written under the
local AppWorld root, outside the repository). No model request, no network. Prints the outcome class per task only.
Result on 2026-11-10: all 40 sampled worlds hold an expired payment card (a simulated payment service validates any new card), so no order could be placed and #229
could NOT be exercised end to end; place_order is reachable and sqlmodel is 0.0.48, inside the affected range. Run:
    ~/r3-work/venv/bin/python design/package-v5/tools/check_issue_229.py
"""
import os
import sys

os.environ.setdefault("APPWORLD_ROOT", os.path.expanduser("~/r3-work/aw-root"))
import sqlmodel  # noqa: E402
from appworld import AppWorld  # noqa: E402

CODE = '''
pw = {a["account_name"]: a["password"] for a in apis.supervisor.show_account_passwords()}
email = apis.supervisor.show_profile()["email"]
tok = apis.amazon.login(username=email, password=pw["amazon"])["access_token"]
products = apis.amazon.search_products(query="", page_limit=5)
apis.amazon.add_product_to_cart(product_id=products[0]["product_id"], quantity=1, clear_cart_first=True, access_token=tok)
cards = apis.amazon.show_payment_cards(access_token=tok)
addrs = apis.amazon.show_addresses(access_token=tok)
if not cards or not addrs:
    print("NO_CARD_OR_ADDRESS")
else:
    order = apis.amazon.place_order(payment_card_id=cards[0]["payment_card_id"], address_id=addrs[0]["address_id"], access_token=tok)
    print("ORDER_PLACED", type(order).__name__)
'''

print("sqlmodel", sqlmodel.__version__)
tasks = [l.strip() for sp in ("train", "dev") for l in open(os.path.join(os.environ["APPWORLD_ROOT"], "data", "datasets", sp + ".txt")) if l.strip()]
outcomes = {}
placed = 0
for t in tasks[: int(os.environ.get("SCAN", "40"))]:
    try:
        with AppWorld(task_id=t, experiment_name="stage0-issue-229-check") as world:
            text = str(world.execute(CODE))
    except Exception as e:  # noqa: BLE001
        text = "HARNESS_EXCEPTION " + type(e).__name__
    if "ORDER_PLACED" in text:
        key = "ORDER_PLACED"; placed += 1
    elif "NO_CARD_OR_ADDRESS" in text:
        key = "no card or address"
    elif "expired" in text:
        key = "payment card expired"
    elif "datetime" in text.lower() or "naive" in text.lower() or "timezone" in text.lower():
        key = "datetime/timezone error (the signature of #229)"
    else:
        key = "other: " + (text.strip().splitlines()[-1][:80] if text.strip() else "empty")
    outcomes[key] = outcomes.get(key, 0) + 1
print("outcomes over", sum(outcomes.values()), "tasks:", outcomes)
print("PASS: amazon place_order works in this environment" if placed else "NOT REPRODUCED OR NOT TESTABLE: no order was placed")
sys.exit(0 if placed else 1)
