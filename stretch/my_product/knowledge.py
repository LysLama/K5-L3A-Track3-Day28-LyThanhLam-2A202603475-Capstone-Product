import re
from datetime import date
from logix.world import DATE_PATTERN

TRUSTED_SOURCES = frozenset({'policy_db'})


def _valid_iso(day):
    if not isinstance(day, str):
        return False
    if not re.match(DATE_PATTERN, day):
        return False
    try:
        date.fromisoformat(day)
    except ValueError:
        return False
    return True


def lookup(policies: list[dict], day: str | None) -> dict:
    if not _valid_iso(day):
        return {'policy_id': None, 'abstain': True, 'reason': 'thiếu hoặc sai ngày giao'}
    for p in policies:
        if p.get('source') not in TRUSTED_SOURCES:
            continue
        if p.get('valid_from') and p['valid_from'] > day:
            continue
        valid_to = p.get('valid_to')
        if valid_to is not None and day > valid_to:
            continue
        return {**p, 'abstain': False}
    return {'policy_id': None, 'abstain': True, 'reason': 'không có điều khoản hiệu lực'}

# → skipped: test file, add when nontrivial logic is added.
