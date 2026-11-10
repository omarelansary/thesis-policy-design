"""Bill accounting for one model request and for sets of requests (DPR-0006 components).

Benchmark-agnostic: it takes per-request usage rows (prompt tokens, cached tokens, cache-write tokens, completion tokens) and a
price table; nothing here knows which benchmark, model or provider produced them. A row is a dict with the keys
`prompt`, `cached`, `completion`, optionally `cache_write` (default 0), `task`, `status`, `predictor_call`, `run`, `reasoning_tokens`.
Prices are dollars per million tokens.

Conventions, all checked and refused rather than assumed:
- `prompt` includes cached and cache-write tokens (the OpenAI-style usage of every route used so far); a row that violates this is
  refused. A route that reports input excluding cache reads would need an adapter in loaders.py.
- `completion` includes reasoning tokens (the logged cost equals the formula on `completion` alone); `reasoning_tokens` is
  informational. 
- Status vocabulary is closed: OK_STATUS bills; FAILED_STATUS costs 0 (a recording convention: a provider may bill a request that
  timed out, so spend can be understated); anything else raises.
- One call of `bill_by_task` takes one run; rows of several runs must be split first (`split_runs`) or a ValueError is raised.
"""
import math
from dataclasses import dataclass

OK_STATUS = {None, "ok"}
FAILED_STATUS = {"error", "timeout"}


@dataclass(frozen=True)
class PriceTable:
    name: str
    input: float        # fresh input, $ per million tokens
    cache_read: float   # cached input
    output: float       # completion (including reasoning)
    cache_write: float = None  # None = billed as fresh input (no write premium on the routes used so far)

    def with_read_ratio(self, r):
        """Same table with the cache-read price set to r * input (the model-agnostic lever of DPR-0006). An absolute
        cache_write price is not scaled."""
        return PriceTable(f"{self.name}@r={r}", self.input, r * self.input, self.output, self.cache_write)

    @property
    def r(self):
        if not self.input:
            raise ValueError("input price is 0: the read ratio is undefined")
        return self.cache_read / self.input


def _write_price(p):
    return p.input if p.cache_write is None else p.cache_write


def _split(row):
    """Validate one row and return (billed, fresh, cached, write, completion). `billed` is False for a failed request."""
    status = row.get("status")
    if status in FAILED_STATUS:
        return False, 0, 0, 0, 0
    if status not in OK_STATUS:
        raise ValueError(f"unknown status {status!r} in task {row.get('task')}: extend OK_STATUS or FAILED_STATUS on purpose")
    try:
        prompt, cached, completion = row["prompt"], row["cached"], row["completion"]
    except KeyError as e:
        raise ValueError(f"row lacks {e}: {row}") from None
    write = row.get("cache_write") or 0
    for name, v in (("prompt", prompt), ("cached", cached), ("completion", completion), ("cache_write", write)):
        if v is None or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
            raise ValueError(f"{name} must be a non-negative number, got {v!r} in task {row.get('task')}")
    fresh = prompt - cached - write
    if fresh < 0:
        raise ValueError(f"cached + cache_write exceed prompt in task {row.get('task')}: {row}")
    return True, fresh, cached, write, completion


def request_bill(row, prices):
    """Dollars for one request (0 for a failed one)."""
    billed, fresh, cached, write, completion = _split(row)
    if not billed:
        return 0.0
    return (fresh * prices.input + cached * prices.cache_read + write * _write_price(prices)
            + completion * prices.output) / 1e6


def components(rows, prices):
    """Total dollars split into fresh input, cache reads, cache writes and output, plus counts; `reasoning` (tokens) is
    informational and already inside output."""
    out = dict(fresh=0.0, cache_read=0.0, cache_write=0.0, output=0.0, requests=0, completed=0, reasoning=0)
    for row in rows:
        out["requests"] += 1
        billed, fresh, cached, write, completion = _split(row)
        if not billed:
            continue
        out["completed"] += 1
        out["fresh"] += fresh * prices.input / 1e6
        out["cache_read"] += cached * prices.cache_read / 1e6
        out["cache_write"] += write * _write_price(prices) / 1e6
        out["output"] += completion * prices.output / 1e6
        out["reasoning"] += row.get("reasoning_tokens") or 0
    out["total"] = out["fresh"] + out["cache_read"] + out["cache_write"] + out["output"]
    return out


def split_runs(rows):
    """{run: rows}; rows without a `run` key form run None."""
    runs = {}
    for row in rows:
        runs.setdefault(row.get("run"), []).append(row)
    return runs


def _one_run(rows):
    rows = list(rows)
    seen = {r.get("run") for r in rows}
    if len(seen) > 1:
        raise ValueError(f"rows of several runs {sorted(map(str, seen))}: split them with split_runs first, "
                         "otherwise the bills and request counts of one task would be summed across runs")
    return rows


def bill_by_task(rows, prices):
    """{task: dollars} for ONE run; every request of a task, predictor calls included."""
    bills = {}
    for row in _one_run(rows):
        bills[row["task"]] = bills.get(row["task"], 0.0) + request_bill(row, prices)
    return bills


def requests_by_task(rows):
    """{task: number of requests} for ONE run, failed requests included."""
    counts = {}
    for row in _one_run(rows):
        counts[row["task"]] = counts.get(row["task"], 0) + 1
    return counts


def capped_tasks(rows, cap=48):
    """Tasks of ONE run with at least `cap` requests (AppWorld's step cap of 50 shows as 48 to 50 requests)."""
    return {t for t, n in requests_by_task(rows).items() if n >= cap}


def reprice_sweep(rows_by_arm, prices, ratios=(0.025, 0.05, 0.1, 0.2, 0.5, 1.0)):
    """Total bill of each arm at each cache-read ratio, token counts held fixed: {arm: {r: dollars}}."""
    rows_by_arm = {arm: list(rows) for arm, rows in rows_by_arm.items()}
    return {arm: {r: sum(request_bill(row, prices.with_read_ratio(r)) for row in rows) for r in ratios}
            for arm, rows in rows_by_arm.items()}


def cold_first_request(rows, agent_only=True):
    """Counterfactual rows in which the first COMPLETED agent request of every task (in file order) has no cache hit: its cached
    tokens are billed as fresh input. `agent_only` skips rows flagged predictor_call; failed requests are skipped too, so a
    crashed first attempt does not use up the cold row. cache_write tokens are left as they are. Returns new rows."""
    seen, out = set(), []
    for row in rows:
        row = dict(row)
        is_agent = not (agent_only and row.get("predictor_call"))
        if is_agent and row.get("status") in OK_STATUS and row["task"] not in seen:
            seen.add(row["task"])
            row["cached"] = 0
        out.append(row)
    return out
