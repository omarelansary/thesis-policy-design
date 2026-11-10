"""Pre-specified estimators for a paired two-arm comparison (stdlib only; estimation, no pass/fail).

Direction: every ratio is treatment / comparator on the arm order the caller passes, so a value below 1 means the first arm is
cheaper. (To report all-tools over subset, pass all-tools first.)
Units: `bills` and `success` are {task: value}; a task id has the form '<scenario>_<n>' and the scenario is the cluster. For any
other id scheme pass `cluster=` explicitly: with the default, a task list in which every task is its own cluster is refused.
Intervals are percentile bootstrap intervals over clusters (linear-interpolated quantiles, resampling clusters with replacement).
They undercover with few clusters (simulated: bill ratio 0.81-0.89 at 8 clusters, 0.89-0.92 at 19, about 0.90-0.92 at 40; success
difference 0.90, 0.94, 0.93), so a result with fewer than 30 clusters carries reliable=False.
"""
import math
import random
import warnings
from collections import namedtuple

Interval = namedtuple("Interval", "point low high n_clusters n_tasks dropped_draws reliable")


def cluster_of(task):
    return task.rsplit("_", 1)[0]


def paired_tasks(a, b, strict=True):
    """Tasks present in both arms. strict=True raises on any task present in only one (a run that crashed before its first
    request would otherwise vanish from both arms silently); strict=False warns and returns the intersection."""
    only = sorted(set(a) ^ set(b))
    if only:
        msg = f"{len(only)} task(s) present in only one arm, e.g. {only[:3]}"
        if strict:
            raise ValueError(msg)
        warnings.warn(msg)
    return sorted(set(a) & set(b))


def ratio_of_totals(treat, comp, tasks=None):
    """Primary bill estimator: total bill of the first arm over total bill of the second, on the same tasks."""
    tasks = tasks if tasks is not None else paired_tasks(treat, comp)
    den = sum(comp[t] for t in tasks)
    return sum(treat[t] for t in tasks) / den if den else float("nan")


def geomean_ratio(treat, comp, tasks=None):
    """Sensitivity (c): geometric mean of per-task ratios, the 'typical task' figure. Tasks with a zero bill in either arm cannot
    enter a ratio; they are skipped with a warning naming how many (a zero-bill task is an extreme case, so read the number
    with that count)."""
    tasks = tasks if tasks is not None else paired_tasks(treat, comp)
    use = [t for t in tasks if treat[t] > 0 and comp[t] > 0]
    if len(use) < len(tasks):
        warnings.warn(f"geomean_ratio skipped {len(tasks) - len(use)} of {len(tasks)} task(s) with a zero bill")
    return math.exp(sum(math.log(treat[t] / comp[t]) for t in use) / len(use)) if use else float("nan")


def winsorise(bills, comp, k=5.0, tasks=None):
    """Sensitivity (b): cap each bill of the dict passed at k times the MEDIAN per-task bill of the comparator arm (over `tasks`,
    default all comparator tasks). Caps only the dict it is given: to cap both arms call it twice with the same comp. Raises on
    an empty comparator or a zero median (which would cap every bill to 0)."""
    vals = sorted((comp[t] for t in tasks) if tasks is not None else comp.values())
    if not vals:
        raise ValueError("empty comparator")
    n = len(vals)
    med = vals[n // 2] if n % 2 else 0.5 * (vals[n // 2 - 1] + vals[n // 2])
    if med <= 0:
        raise ValueError("comparator median bill is 0: a cap of k x 0 is meaningless")
    return {t: min(v, k * med) for t, v in bills.items()}


def drop_capped_pairs(tasks, capped_treat, capped_comp):
    """Sensitivity (a): drop tasks that were step-capped in either arm; arguments are sets of task ids. Same tasks in both arms."""
    return [t for t in tasks if t not in capped_treat and t not in capped_comp]


def ratio_of_means_uncapped(treat, comp, capped_treat, capped_comp):
    """Sensitivity (d), the figure of ASSESSMENT 9.6 (4.1 for GLM, 2.59 for MiniMax): mean bill per uncapped run of the first arm
    over that of the second, each arm with its OWN step-capped runs removed (the arms then cover different tasks). It answers
    'what does a typical non-runaway run cost', not 'the same tasks in both arms' (that is sensitivity (a)). Direction as every
    other ratio: treatment / comparator. Returns NaN if either arm has no uncapped run or the comparator mean is 0."""
    t = [v for k, v in treat.items() if k not in capped_treat]
    c = [v for k, v in comp.items() if k not in capped_comp]
    if not t or not c or sum(c) == 0:
        return float("nan")
    return (sum(t) / len(t)) / (sum(c) / len(c))


def mean_difference(a, b, tasks=None):
    """Paired difference of per-task means (success rates averaged over runs), a minus b. NaN on no tasks."""
    tasks = tasks if tasks is not None else paired_tasks(a, b)
    return sum(a[t] - b[t] for t in tasks) / len(tasks) if tasks else float("nan")


def _quantile(sorted_vals, q):
    """Linear-interpolated quantile (type 7) of an ascending list."""
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (pos - lo) * (sorted_vals[hi] - sorted_vals[lo])


def cluster_bootstrap(stat, tasks, B=5000, seed=0, level=0.95, cluster=None, min_B=1000, max_dropped=0.01):
    """Percentile interval of stat(list_of_tasks) over cluster resamples. Returns an Interval(point, low, high, n_clusters, n_tasks,
    dropped_draws, reliable). Refuses: fewer than 2 clusters; every task its own cluster under the default key; a non-finite point
    estimate; B < min_B; more than max_dropped of the draws non-finite. reliable is False below 30 clusters."""
    tasks = list(tasks)
    key = cluster or cluster_of
    groups = {}
    for t in tasks:
        groups.setdefault(key(t), []).append(t)
    names = sorted(groups)
    if len(names) < 2:
        raise ValueError(f"{len(names)} cluster(s): an interval needs at least 2")
    if cluster is None and len(names) == len(tasks) and len(tasks) > 1:
        raise ValueError("every task is its own cluster under the default '<scenario>_<n>' key; pass cluster= explicitly")
    if B < min_B:
        raise ValueError(f"B={B} is below min_B={min_B}")
    point = stat(tasks)
    if not math.isfinite(point):
        raise ValueError(f"the point estimate is not finite ({point})")
    rng = random.Random(seed)
    draws, dropped = [], 0
    for _ in range(B):
        sample = []
        for _ in names:
            sample.extend(groups[names[rng.randrange(len(names))]])
        d = stat(sample)
        if math.isfinite(d):
            draws.append(d)
        else:
            dropped += 1
    if dropped > max_dropped * B:
        raise ValueError(f"{dropped} of {B} resamples gave a non-finite statistic (more than {max_dropped:.0%})")
    draws.sort()
    reliable = len(names) >= 30
    if not reliable:
        warnings.warn(f"only {len(names)} clusters: the percentile interval undercovers (reliable=False)")
    return Interval(point, _quantile(draws, (1 - level) / 2), _quantile(draws, (1 + level) / 2), len(names), len(tasks),
                    dropped, reliable)


def bill_ratio_ci(treat, comp, tasks=None, strict=True, **kw):
    tasks = tasks if tasks is not None else paired_tasks(treat, comp, strict)
    return cluster_bootstrap(lambda ts: ratio_of_totals(treat, comp, ts), tasks, **kw)


def success_difference_ci(a, b, tasks=None, strict=True, **kw):
    tasks = tasks if tasks is not None else paired_tasks(a, b, strict)
    return cluster_bootstrap(lambda ts: mean_difference(a, b, ts), tasks, **kw)


def adjusted_level(alpha, k):
    """Per-interval confidence level for k simultaneous intervals (Bonferroni). Needs B large enough for the tails."""
    if k < 1 or not 0 < alpha < 1:
        raise ValueError("need k >= 1 and 0 < alpha < 1")
    return 1 - alpha / k


def discordant_tasks(run1, run2):
    """Tasks whose pass/fail differs between two identical runs of one arm ({task: 0/1} in); raises if the runs cover
    different tasks."""
    paired_tasks(run1, run2)
    return sorted(t for t in run1 if run1[t] != run2[t])
