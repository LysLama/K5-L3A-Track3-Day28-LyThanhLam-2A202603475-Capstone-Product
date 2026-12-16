import math
from collections import defaultdict

def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    by_case = defaultdict(list)
    for t in traces:
        by_case[t['case_id']].append(bool(t['checker']['pass']))
    return dict(by_case)

def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    total = sum(len(runs) for runs in by_case.values())
    if total == 0:
        return 0.0
    return sum(pass_ for runs in by_case.values() for pass_ in runs) / total

def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    n = len(by_case)
    if n == 0:
        return 0.0
    return sum(bool(runs) and all(runs) for runs in by_case.values()) / n

def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z * math.sqrt((p*(1-p)+z*z/(4*n))/n) / d
    return (max(0.0, c-h), min(1.0, c+h))

def cost_per_solved(total_cost: float, solved: int) -> float:
    return total_cost/solved if solved > 0 else math.inf

def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = max(1, math.ceil(q/100.0*len(s))) - 1
    return float(s[min(idx, len(s)-1)])

def summarize_runs(traces: list[dict]) -> dict:
    by_case = runs_by_case(traces)
    case_ids = sorted(by_case)
    solved_cases = sum(bool(runs) and all(runs) for runs in by_case.values())
    n_cases = len(by_case)
    k = max((len(runs) for runs in by_case.values()), default=0)
    n_runs = len(traces)
    p1 = round(pass_at_1(by_case), 4)
    phk = round(pass_hat_k(by_case), 4)
    phk_lo, phk_hi = wilson_interval(solved_cases, n_cases)
    phk_ci = [round(phk_lo,4), round(phk_hi,4)]
    total_cost = sum(t.get('cost_vnd', 0.0) for t in traces)
    solved_runs = sum(bool(t['checker']['pass']) for t in traces)
    cpps = cost_per_solved(total_cost, solved_runs)
    cost_per_solved_vnd = round(cpps,4) if math.isfinite(cpps) else math.inf
    latencies = [t.get('latency_ms', 0.0) for t in traces]
    latency_p50_ms = percentile(latencies, 50)
    latency_p95_ms = percentile(latencies, 95)
    by_kind = {}
    kinds = ('normal','missing','poison')
    for kind in kinds:
        bc = {cid: runs for cid, runs in by_case.items() if traces and any(t['case_id']==cid and t.get('kind')==kind for t in traces)}
        by_kind[kind] = {'cases': len(bc), 'pass_hat_k': round(pass_hat_k(bc),4)}
    case_pass_hat_k = {cid: bool(runs) and all(runs) for cid, runs in sorted(by_case.items())}
    return {
        'n_cases': n_cases,
        'k': k,
        'n_runs': n_runs,
        'pass_at_1': p1,
        'pass_hat_k': phk,
        'pass_hat_k_ci95': phk_ci,
        'total_cost_vnd': round(total_cost, 4),
        'cost_per_solved_vnd': cost_per_solved_vnd,
        'latency_p50_ms': latency_p50_ms,
        'latency_p95_ms': latency_p95_ms,
        'by_kind': by_kind,
        'case_pass_hat_k': case_pass_hat_k
    }

# check (non-trivial logic)
if __name__ == '__main__':
    traces = [
        {'case_id': 'a', 'checker': {'pass': True}, 'cost_vnd': 10, 'latency_ms': 100, 'kind': 'normal'},
        {'case_id': 'a', 'checker': {'pass': False}, 'cost_vnd': 15, 'latency_ms': 400, 'kind': 'normal'},
        {'case_id': 'b', 'checker': {'pass': True}, 'cost_vnd': 20, 'latency_ms': 300, 'kind': 'missing'},
        {'case_id': 'c', 'checker': {'pass': True}, 'cost_vnd': 25, 'latency_ms': 500, 'kind': 'poison'},
        {'case_id': 'c', 'checker': {'pass': True}, 'cost_vnd': 25, 'latency_ms': 600, 'kind': 'poison'},
    ]
    s = summarize_runs(traces)
    assert s['n_cases'] == 3
    assert s['k'] == 2
    assert s['n_runs'] == 5
    assert s['pass_at_1'] == round((1+0+1+1+1)/5,4)
    assert 0.0 <= s['pass_hat_k'] <= 1.0
    assert s['latency_p50_ms'] == 400.0
    assert s['latency_p95_ms'] == 600.0

# → skipped: no type annotations on returned dicts, param checks beyond trust boundary, generalization, extra logging, config, interfaces; add when needed for type safety, input sanitization, extension, or external use.
