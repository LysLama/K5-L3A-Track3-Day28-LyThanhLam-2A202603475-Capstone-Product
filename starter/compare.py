from math import comb

def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    keys = before.keys() & after.keys()
    both_pass = both_fail = fixed = broken = 0
    for k in keys:
        b, a = before[k], after[k]
        if b and a:
            both_pass += 1
        elif not b and not a:
            both_fail += 1
        elif not b and a:
            fixed += 1
        elif b and not a:
            broken += 1
    return {'both_pass': both_pass, 'both_fail': both_fail, 'fixed': fixed, 'broken': broken}

def mcnemar_exact_p(fixed: int, broken: int) -> float:
    n = fixed + broken
    if n == 0:
        return 1.0
    k = min(fixed, broken)
    s = sum(comb(n, i) for i in range(k + 1))
    return min(1.0, 2.0 * s / (2 ** n))

def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    sb, sa, sf = sha_before.strip(), sha_after.strip(), frozen_sha.strip()
    return bool(sb) and sb == sa == sf

def compare_runs(
    before: dict,
    after: dict,
    sha_before: str,
    sha_after: str,
    frozen_sha: str
) -> dict:
    paired = paired_table(before['case_pass_hat_k'], after['case_pass_hat_k'])
    regressed_cases = sorted(
        c for c in before['case_pass_hat_k']
        if c in after['case_pass_hat_k'] and before['case_pass_hat_k'][c] and not after['case_pass_hat_k'][c]
    )
    return {
        'same_manifest': same_manifest(sha_before, sha_after, frozen_sha),
        'paired': paired,
        'mcnemar_p': round(mcnemar_exact_p(paired['fixed'], paired['broken']), 6),
        'delta_pass_hat_k': round(after['pass_hat_k'] - before['pass_hat_k'], 4),
        'delta_cost_per_solved_vnd': round(after['cost_per_solved_vnd'] - before['cost_per_solved_vnd'], 4),
        'regressed_cases': regressed_cases
    }
