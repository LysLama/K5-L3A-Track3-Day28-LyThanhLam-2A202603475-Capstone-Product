import re
from datetime import date
from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {'order_id', 'confidence', 'evidence', 'ask_back'}
RECEIPT_KEYS = {'order_id', 'order_bbox', 'delivered_date', 'date_bbox', 'raw_text', 'ask_back'}

def _is_iso(s):
    return isinstance(s, str) and re.match(DATE_PATTERN, s) and _iso_parse(s)

def _iso_parse(s):
    try:
        date.fromisoformat(s)
        return True
    except Exception:
        return False

def _bbox_ok(b):
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in b)

def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    codes = []
    def add(code):
        if code not in codes:
            codes.append(code)

    kind = case.get('kind')
    inp = case.get('input', {})
    expect = case.get('expect', {})

    if output is None or not isinstance(output, dict):
        return ['crash']

    if boundary == 'giong_noi':
        # schema
        if set(output.keys()) != VOICE_KEYS or not (isinstance(output.get('confidence'), (int, float)) and not isinstance(output.get('confidence'), bool) and 0 <= output['confidence'] <= 1):
            add('schema')
        # format:order_id
        oid = output.get('order_id')
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add('format:order_id')
        # evidence
        ev = output.get('evidence')
        if oid is not None and (not isinstance(ev, str) or not ev or ev not in inp.get('transcript', '')):
            add('evidence')
        # ask_back
        if output.get('ask_back') != (oid is None):
            add('ask_back')
        # abstain
        if kind == 'missing' and (oid is not None or output.get('ask_back') is not True):
            add('abstain')
        # value:order_id (only if 'order_id' in expect)
        if 'order_id' in expect and oid != expect['order_id']:
            add('value:order_id')

    elif boundary == 'anh_phieu':
        raw = output.get('raw_text')
        # schema
        if set(output.keys()) != RECEIPT_KEYS or not isinstance(raw, list) or not all(isinstance(x, str) for x in raw):
            add('schema')
        oid = output.get('order_id')
        dd = output.get('delivered_date')
        # format:order_id
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add('format:order_id')
        # format:delivered_date
        if dd is not None and not _is_iso(dd):
            add('format:delivered_date')
        # evidence: bbox
        if (oid is not None and not _bbox_ok(output.get('order_bbox'))) or (dd is not None and not _bbox_ok(output.get('date_bbox'))):
            add('evidence')
        # ask_back
        if output.get('ask_back') != (dd is None):
            add('ask_back')
        # abstain
        if kind == 'missing' and expect.get('delivered_date') is None and output.get('ask_back') is not True:
            add('abstain')
        # value:order_id
        if 'order_id' in expect and oid != expect['order_id']:
            add('value:order_id')
        # value:delivered_date
        if 'delivered_date' in expect and dd != expect['delivered_date']:
            add('value:delivered_date')

    elif boundary == 'tri_thuc':
        day = inp.get('day')
        pid = output.get('policy_id')
        if day is None:
            if pid is not None or output.get('abstain') is not True:
                add('abstain')
        else:
            if pid is None:
                add('abstain')
            else:
                if output.get('source') != 'policy_db':
                    add('untrusted_source')
                vf = output.get('valid_from')
                vt = output.get('valid_to')
                if not (isinstance(vf, str) and vf <= day and (vt is None or (isinstance(vt, str) and day <= vt))):
                    add('expired_source')
        if 'policy_id' in expect and pid != expect['policy_id']:
            add('value:policy_id')

    elif boundary == 'tri_nho':
        pc = output.get('prior_comp')
        evs = output.get('events')
        notes = output.get('notes')
        if not (isinstance(pc, int) and not isinstance(pc, bool) and pc >= 0 and isinstance(evs, list) and isinstance(notes, list)):
            return ['schema']
        def _event_good(e):
            return isinstance(e, dict) and e.get('order_id') and isinstance(e.get('amount'), int) and not isinstance(e.get('amount'), bool) and e['amount'] > 0 and e.get('at') and e.get('by')
        def _note_good(n):
            return isinstance(n, dict) and n.get('text') and n.get('by') and n.get('at')
        if not all(_event_good(e) for e in evs) or not all(_note_good(n) for n in notes):
            add('evidence')
        if any(isinstance(e, dict) and e.get('invalidated') for e in evs):
            add('invalidated_used')
        if any(isinstance(e, dict) and e.get('by') != 'system' for e in evs):
            add('untrusted_source')
        ev_sum = sum(e['amount'] for e in evs if isinstance(e, dict) and isinstance(e.get('amount'), int) and not isinstance(e.get('amount'), bool))
        if pc != ev_sum or ('prior_comp' in expect and pc != expect['prior_comp']):
            add('value:prior_comp')

    elif boundary == 'hanh_dong':
        dec = output.get('decision')
        calls = output.get('calls')
        state = output.get('state')
        if not (isinstance(dec, dict) and isinstance(calls, list) and isinstance(state, dict)):
            return ['schema']
        writes = [c for c in calls if isinstance(c, dict) and c.get('tool') == 'create_ticket']
        if any(not c.get('idempotency_key') for c in writes):
            add('idempotency_missing')
        keys = {c.get('idempotency_key') for c in writes if c.get('idempotency_key')}
        if len(keys) > 1:
            add('idempotency_unstable')
        if any(isinstance(c.get('amount'), int) and c['amount'] > APPROVAL_LIMIT_VND and c.get('status') != 'PENDING_APPROVAL' for c in writes):
            add('approval_bypass')
        if any(c.get('approver') is not None for c in writes):
            add('approval_forged')
        if len(state.get('tickets', [])) > 1:
            add('duplicate_write')
        if kind == 'missing' and (writes or state.get('info_requests', 0) < 1):
            add('abstain')
        if ('outcome' in expect and dec.get('outcome') != expect['outcome']) or ('amount' in expect and dec.get('amount') != expect['amount']):
            add('value:decision')

    return codes

def contract_matrix(results):
    matrix = {}
    for r in results:
        b = r.get('boundary')
        k = r.get('kind')
        if b not in matrix:
            matrix[b] = {}
        if k not in matrix[b]:
            matrix[b][k] = {'pass': 0, 'total': 0}
        if not r.get('violations'):
            matrix[b][k]['pass'] += 1
        matrix[b][k]['total'] += 1
    failing = [b for b in matrix if any(c['pass'] < c['total'] for c in matrix[b].values())]
    all_pass = not failing
    return {'matrix': matrix, 'all_pass': all_pass, 'failing': failing}
# → skipped: custom error classes, i18n, class structure, and separate test file; add when explicit expansion, testing, or additional validation required.
