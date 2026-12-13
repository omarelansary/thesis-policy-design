"""Lead (2026-12-13; AUTH-079): zero-model, no-network check of AppWorld issue #229 in the CURRENT ~/r3-work/venv. Extends tools/check_issue_229.py:
every train/dev world (147), every payment card of the supervisor (not only the first), one product, place_order through AppWorld's own API inside a
throwaway world (experiment name rq-issue-229-check). Prints outcome classes only. Expected: sqlmodel 0.0.48 -> datetime/timezone error on usable
cards; a version below 0.0.45 -> ORDER_PLACED.  Run: ~/r3-work/venv/bin/python design/package-v5/tools/rq/check_place_order.py [SCAN]"""
import os, sys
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
for c in cards:
    try:
        order = apis.amazon.place_order(payment_card_id=c["payment_card_id"], address_id=addrs[0]["address_id"], access_token=tok)
        print("ORDER_PLACED")
        break
    except Exception as e:
        print("CARD_FAIL", str(e)[:160].replace("\\n", " "))
'''
print("sqlmodel", sqlmodel.__version__)
root = os.environ["APPWORLD_ROOT"]
tasks = [l.strip() for sp in ("train", "dev") for l in open(os.path.join(root, "data", "datasets", sp + ".txt")) if l.strip()]
n = int(sys.argv[1]) if len(sys.argv) > 1 else len(tasks)
out = {"ORDER_PLACED": 0, "datetime/timezone error (#229 signature)": 0, "only expired cards": 0, "no card or address": 0, "other": 0}
examples = []
for t in tasks[:n]:
    try:
        with AppWorld(task_id=t, experiment_name="rq-issue-229-check") as world:
            text = str(world.execute(CODE))
    except Exception as e:  # noqa: BLE001
        text = "HARNESS_EXCEPTION " + type(e).__name__
    low = text.lower()
    if "ORDER_PLACED" in text: k = "ORDER_PLACED"
    elif "datetime" in low or "naive" in low or "timezone" in low or "offset-" in low: k = "datetime/timezone error (#229 signature)"
    elif "NO_CARD_OR_ADDRESS" in text: k = "no card or address"
    elif "CARD_FAIL" in text and "expired" in low: k = "only expired cards"
    else: k = "other"
    out[k] += 1
    if k in ("other", "datetime/timezone error (#229 signature)") and len(examples) < 3: examples.append((t, text.strip()[-300:]))
print("outcomes over", n, "worlds:", out)
for e in examples: print("example", e)
