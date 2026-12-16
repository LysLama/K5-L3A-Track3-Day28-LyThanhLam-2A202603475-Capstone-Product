from typing import Dict

WHISPER_HALLUCINATIONS = (
    'hãy subscribe cho kênh ghiền mì gõ',
    'cảm ơn các bạn đã theo dõi',
    'đăng ký kênh để không bỏ lỡ'
)

import re

def strip_whisper_hallucinations(text: str) -> str:
    res = text
    for p in WHISPER_HALLUCINATIONS:
        res = re.sub(re.escape(p), '', res, flags=re.IGNORECASE)
    return res.strip()

def parse(transcript: str) -> Dict:
    cleaned = strip_whisper_hallucinations(transcript)
    if not cleaned.strip():
        return {'order_id': None, 'confidence': 0.0, 'evidence': '', 'ask_back': True}
    import product.voice  # ponytail: circular import risk; refactor to avoid if it causes trouble
    result = product.voice.parse(cleaned)
    if result.get('order_id') and result.get('evidence') not in transcript:
        result = product.voice.parse(transcript)
    return result

# self-check
if __name__ == '__main__':
    assert strip_whisper_hallucinations("Cảm ơn các bạn đã theo dõi, hãy SUBSCRIBE cho kênh ghiền mì gõ!") == ", !"
