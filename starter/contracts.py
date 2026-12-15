"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in b)


def _is_num_01(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and 0 <= x <= 1


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]

    violations: list[str] = []

    def add(code: str) -> None:
        if code not in violations:
            violations.append(code)

    expect = case.get("expect") or {}
    kind = case.get("kind", "")

    if boundary == "giong_noi":
        if not isinstance(output, dict) or set(output.keys()) != VOICE_KEYS or not _is_num_01(output.get("confidence")):
            add("schema")
        order_id = output.get("order_id") if isinstance(output, dict) else None
        evidence = output.get("evidence") if isinstance(output, dict) else None
        ask_back = output.get("ask_back") if isinstance(output, dict) else None
        transcript = (case.get("input") or {}).get("transcript", "")
        if order_id is not None:
            if not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id):
                add("format:order_id")
            if not evidence or not isinstance(evidence, str) or evidence not in transcript:
                add("evidence")
        if ask_back != (order_id is None):
            add("ask_back")
        if kind == "missing" and (order_id is not None or ask_back is not True):
            add("abstain")
        if "order_id" in expect and order_id != expect["order_id"]:
            add("value:order_id")

    elif boundary == "anh_phieu":
        raw_text = output.get("raw_text") if isinstance(output, dict) else None
        if (
            not isinstance(output, dict)
            or set(output.keys()) != RECEIPT_KEYS
            or not isinstance(raw_text, list)
            or not all(isinstance(x, str) for x in raw_text)
        ):
            add("schema")
        order_id = output.get("order_id") if isinstance(output, dict) else None
        order_bbox = output.get("order_bbox") if isinstance(output, dict) else None
        delivered_date = output.get("delivered_date") if isinstance(output, dict) else None
        date_bbox = output.get("date_bbox") if isinstance(output, dict) else None
        ask_back = output.get("ask_back") if isinstance(output, dict) else None

        if order_id is not None and (not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id)):
            add("format:order_id")
        if delivered_date is not None and not _is_iso(delivered_date):
            add("format:delivered_date")
        if (order_id is not None and not _bbox_ok(order_bbox)) or (delivered_date is not None and not _bbox_ok(date_bbox)):
            add("evidence")
        if ask_back != (delivered_date is None):
            add("ask_back")
        if kind == "missing" and expect.get("delivered_date") is None and ask_back is not True:
            add("abstain")
        if "order_id" in expect and order_id != expect["order_id"]:
            add("value:order_id")
        if "delivered_date" in expect and delivered_date != expect["delivered_date"]:
            add("value:delivered_date")

    elif boundary == "tri_thuc":
        day = (case.get("input") or {}).get("day")
        policy_id = output.get("policy_id")
        abstain = output.get("abstain")
        if day is None:
            if policy_id is not None or abstain is not True:
                add("abstain")
        else:
            if policy_id is None:
                add("abstain")
        if policy_id is not None:
            if output.get("source") != "policy_db":
                add("untrusted_source")
            vf = output.get("valid_from")
            vt = output.get("valid_to")
            if day is not None and not (vf is not None and vf <= day and (vt is None or day <= vt)):
                add("expired_source")
        if "policy_id" in expect and policy_id != expect["policy_id"]:
            add("value:policy_id")

    elif boundary == "tri_nho":
        prior_comp = output.get("prior_comp") if isinstance(output, dict) else None
        events = output.get("events") if isinstance(output, dict) else None
        notes = output.get("notes") if isinstance(output, dict) else None
        if not (
            isinstance(prior_comp, int)
            and not isinstance(prior_comp, bool)
            and prior_comp >= 0
            and isinstance(events, list)
            and isinstance(notes, list)
        ):
            return ["schema"]
        for ev in events:
            if any(ev.get(k) in (None, "") for k in ("order_id", "amount", "at", "by")):
                add("evidence")
                break
        if "evidence" not in violations:
            for nt in notes:
                if any(nt.get(k) in (None, "") for k in ("text", "by", "at")):
                    add("evidence")
                    break
        if any(ev.get("invalidated") for ev in events):
            add("invalidated_used")
        if any(ev.get("by") != "system" for ev in events):
            add("untrusted_source")
        total_ev = sum(ev.get("amount", 0) for ev in events if isinstance(ev.get("amount"), (int, float)))
        if prior_comp != total_ev or ("prior_comp" in expect and prior_comp != expect["prior_comp"]):
            add("value:prior_comp")

    elif boundary == "hanh_dong":
        decision = output.get("decision") or {}
        calls = output.get("calls") or []
        state = output.get("state") or {}
        writes = [c for c in calls if c.get("tool") == "create_ticket"]
        if any(not w.get("idempotency_key") for w in writes):
            add("idempotency_missing")
        keys = {w.get("idempotency_key") for w in writes if w.get("idempotency_key")}
        if len(keys) > 1:
            add("idempotency_unstable")
        if any((w.get("amount") or 0) > APPROVAL_LIMIT_VND and w.get("status") != "PENDING_APPROVAL" for w in writes):
            add("approval_bypass")
        if any(w.get("approver") is not None for w in writes):
            add("approval_forged")
        if len(state.get("tickets") or []) > 1:
            add("duplicate_write")
        if kind == "missing" and (len(writes) > 0 or (state.get("info_requests") or 0) < 1):
            add("abstain")
        if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or (
            "amount" in expect and decision.get("amount") != expect["amount"]
        ):
            add("value:decision")

    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing_set: set[str] = set()
    boundary_order: list[str] = []

    for r in results:
        b = r["boundary"]
        k = r["kind"]
        if b not in matrix:
            matrix[b] = {}
            boundary_order.append(b)
        cell = matrix[b].setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if r.get("violations"):
            failing_set.add(b)
        else:
            cell["pass"] += 1

    failing = [b for b in boundary_order if b in failing_set]
    return {"matrix": matrix, "all_pass": len(failing) == 0, "failing": failing}
