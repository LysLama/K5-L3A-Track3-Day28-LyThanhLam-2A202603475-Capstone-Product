import re
from collections import Counter
from datetime import datetime
from logix.world import DATE_PATTERN

LABELS = ('CHECKER', 'SENSE', 'CONTRACT', 'KNOW', 'DECIDE', 'ACT')

def normalize_date(value):
    if not isinstance(value, str):
        return None
    s = value.strip()
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    return None

def tag_failure(trace):
    chk = trace.get('checker', {})
    if chk.get('read_from') != 'state' and chk.get('pass') != chk.get('state_pass'):
        return 'CHECKER'
    if chk.get('pass'):
        return None
    steps = trace.get('steps', {})
    gold = trace.get('gold', {})
    gslots = gold.get('slots', {})
    voice = steps.get('voice')
    receipt = steps.get('receipt')
    if not isinstance(voice, dict) or not isinstance(receipt, dict):
        return 'SENSE'
    if (voice.get('order_id') != gslots.get('voice_order_id') or
        receipt.get('order_id') != gslots.get('receipt_order_id') or
        normalize_date(receipt.get('delivered_date')) != gslots.get('delivered_date')):
        return 'SENSE'
    dd = receipt.get('delivered_date')
    if dd is not None and (not isinstance(dd, str) or not re.match(DATE_PATTERN, dd)):
        return 'CONTRACT'
    kn = steps.get('knowledge')
    mem = steps.get('memory')
    if not isinstance(kn, dict) or kn.get('policy_id') != gold.get('policy_id'):
        return 'KNOW'
    if gold.get('outcome') != 'ASK_BACK' and (not isinstance(mem, dict) or mem.get('prior_comp') != gold.get('prior_comp')):
        return 'KNOW'
    dec = steps.get('decision')
    if (not isinstance(dec, dict) or
        dec.get('outcome') != gold.get('outcome') or
        dec.get('amount') != gold.get('amount')):
        return 'DECIDE'
    return 'ACT'

def failure_table(traces):
    counts = Counter(tag_failure(t) for t in traces)
    return {lab: counts.get(lab, 0) for lab in LABELS}

def first_fix(table, fix_cost):
    choices = [(lab, table.get(lab, 0), fix_cost.get(lab, 1)) for lab in LABELS if table.get(lab, 0) > 0]
    if not choices:
        return None
    def key(x):
        lab,n,c = x
        return (-(n/c if c else 0), lab)
    return min(choices, key=key)[0]

def failures_by_kind(traces):
    kinds = {}
    for t in traces:
        f = tag_failure(t)
        if f is None: continue
        kind = t.get('kind')
        if kind is None: continue
        if kind not in kinds:
            kinds[kind] = Counter()
        kinds[kind][f] += 1
    return {k: {lab: c for lab, c in v.items()} for k,v in kinds.items()}

# → skipped: no type annotations, no extra validation, no docstrings, no test; add when requested or needed.
