import re

WORD2DIGIT = {
    'không': '0',
    'linh': '0',
    'một': '1',
    'mốt': '1',
    'hai': '2',
    'ba': '3',
    'bốn': '4',
    'tư': '4',
    'năm': '5',
    'lăm': '5',
    'sáu': '6',
    'bảy': '7',
    'bẩy': '7',
    'tám': '8',
    'chín': '9',
}
FILLERS = {'à', 'ừ', 'ờ', 'thì', 'là', 'số'}
_WRITTEN = re.compile(r'\b(dh)[\s\-]?(\d{3})\b', re.I)

def parse(transcript: str) -> dict:
    candidates = []
    # Written: DH-123, dh 123, DH123
    for m in _WRITTEN.finditer(transcript):
        oid = f"DH-{m.group(2)}"
        candidates.append((m.start(), oid, 0.95, m.group(0)))
    # Spoken: đê hát ... (must yield exactly 3 digits!)
    lower = transcript.lower()
    for m in re.finditer(r'đê\s+hát', lower):
        digits = []
        last_tok_end = 0
        scan = lower[m.end():]
        for tok in re.finditer(r'[^\s,.!?]+', scan):
            word = tok.group(0)
            if word in WORD2DIGIT:
                digits.append(WORD2DIGIT[word])
                last_tok_end = tok.end()
                if len(digits) == 3:
                    break
            elif word in FILLERS:
                last_tok_end = tok.end()
                continue
            else:
                break
        if len(digits) == 3:
            evidence = transcript[m.start():m.end() + last_tok_end]
            oid = "DH-" + ''.join(digits)
            candidates.append((m.start(), oid, 0.8, evidence))
    if candidates:
        _, oid, conf, ev = max(candidates, key=lambda x: x[0])
        return {
            'order_id': oid,
            'confidence': conf,
            'evidence': ev,
            'ask_back': False
        }
    return {
        'order_id': None,
        'confidence': 0.0,
        'evidence': '',
        'ask_back': True
    }

# check
if __name__ == "__main__":
    assert parse("Tôi muốn tra cứu đơn hàng DH-123.")['order_id'] == "DH-123"
    assert parse("Đê hát một hai ba")['order_id'] == "DH-123"
    assert parse("đê hát một linh ba")['order_id'] == "DH-103"
    assert parse("đê hát năm bốn sáu")['order_id'] == "DH-546"
    assert parse("Tôi muốn tra cứu đơn hàng DH 555.")['order_id'] == "DH-555"
    assert parse("đê hát ừ không bảy ba")['order_id'] == "DH-073"
    assert parse("đê hát một linh ba năm bảy")['order_id'] is None
    assert parse("Tôi không nhớ mã đơn.")['ask_back'] is True
    assert parse("Tôi đọc nhầm, đê hát hai ba bốn rồi đê hát bốn ba hai")['order_id'] == "DH-432"
    assert parse("Tôi nói nhầm, DH-123, ý tôi là DH-555")['order_id'] == "DH-555"
