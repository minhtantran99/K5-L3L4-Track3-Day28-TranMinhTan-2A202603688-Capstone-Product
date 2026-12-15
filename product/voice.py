"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số", "không"}   # từ đệm hay gặp: "à", "thì", "không"...
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates: list[tuple[int, str, float, str]] = []

    for m in _WRITTEN.finditer(transcript):
        candidates.append((m.start(), f"DH-{m.group(2)}", 0.95, m.group(0)))

    low = transcript.lower()
    start = 0
    while True:
        pos = low.find("đê hát", start)
        if pos < 0:
            break
        after_pos = pos + len("đê hát")
        digits: list[str] = []
        last_end = 0
        for m_tok in re.finditer(r"[^\s,.!?]+", low[after_pos:]):
            tok = m_tok.group(0)
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                last_end = m_tok.end()
            elif tok in FILLERS:
                last_end = m_tok.end()
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:
            span = transcript[pos:after_pos + last_end]
            candidates.append((pos, "DH-" + "".join(digits), 0.8, span))
        start = after_pos

    if candidates:
        _, oid, conf, span = max(candidates, key=lambda x: x[0])
        out.update(order_id=oid, confidence=conf, evidence=span, ask_back=False)
    return out
