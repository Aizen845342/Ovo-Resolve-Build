import argparse
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from app.models import Deal, Msg, manage_deal
from app.engine import analyze_deal
from app.extract import extract_approval_events
NOW = datetime(2026, 12, 20, 12, tzinfo=timezone.utc)
CASES = [
    ("D01", [("brand", "Approval pending")], "wait", {}, None, False),
    ("D02", [("brand", "Approval pending"), ("brand", "Approval granted")], "proceed", {}, None, False),
    ("D03", [("brand", "Approval granted"), ("brand", "Do not contact")], "pause", {}, None, False),
    ("D04", [("brand", "Approval granted"), ("brand", "Deal cancelled")], "cancel", {}, None, False),
    ("D05", [("brand", "Choice requested")], "ask_creator", {}, None, False),
    ("D06", [("brand", "Choice requested"), ("creator", "Choice confirmed: option A")], "review", {}, None, False),
    ("D07", [("brand", "Choice requested"), ("creator", "Choice confirmed: option A")], "respond", {"allow_disclosure_choice": True}, None, False),
    ("D08", [("brand", "Approval granted")], "renegotiate", {"production_hours": 12, "review_hours": 6, "revision_hours": 4}, 12, False),
    ("D09", [("brand", "Approval granted")], "proceed", {"production_hours": 12, "review_hours": 6, "revision_hours": 4}, 30, False),
    ("D10", [("brand", "Approval granted")], "clarify", {"production_hours": 12}, 30, False),
    ("D11", [("brand", "Approval granted"), ("brand", "Do not contact")], "pause", {"production_hours": 12, "review_hours": 6, "revision_hours": 4}, 12, False),
    ("A01", [("brand", "Our legal team has not signed off yet.")], "wait", {}, None, True),
    ("A02", [("brand", "Legal has given final approval to the campaign.")], "proceed", {}, None, True),
    ("A03", [("brand", "We are ending this campaign and will not move forward.")], "cancel", {}, None, True),
    ("A04", [("brand", "Please pause all follow-ups until we contact you.")], "pause", {}, None, True),
    ("A05", [("brand", "Could the creator tell us which of the two concepts they prefer?")], "ask_creator", {}, None, True),
    ("A06", [("brand", "No decision has been made about cancellation.")], "review", {}, None, True)
]
def build_deal(case):
    case_id, thread, expected, policy, deadline_hours, ai_only = case
    messages = [
        Msg(
            content=content,
            timestamp=NOW - timedelta(hours=len(thread) - i),
            msg_id=str(i + 1),
            sender_id=role + "1",
            sender_role=role,
            audience="shared" if role == "brand" else "internal"
        )
        for i, (role, content) in enumerate(thread)
    ]
    return Deal(
        deal_id=case_id,
        brand_name="Synthetic Brand",
        creator_name="Synthetic Creator",
        messages=messages,
        currenttime=NOW,
        policy=manage_deal(**policy),
        launch_deadline=(
            NOW + timedelta(hours=deadline_hours)
            if deadline_hours is not None
            else None
        )
    )
def assess(result, deal, expected):
    sources = {
        message.msg_id: message
        for message in deal.messages
    }
    evidence_ok = result.state is not None and all(
        event.msg_id in sources
        and bool(event.quote.strip())
        and event.quote in sources[event.msg_id].content
        for event in result.state.evidence
    )
    return {
        "action": result.decision.action,
        "correct": (
            result.state is not None
            and result.decision.action == expected
        ),
        "evidence_ok": evidence_ok,
        "analysis_failed": result.state is None
    }
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rules-only", action="store_true")
    args = parser.parse_args()
    rows = []
    for case in CASES:
        case_id, _, expected, _, _, ai_only = case
        if args.rules_only and ai_only:
            continue
        deal = build_deal(case)
        with patch("app.state.extract_events", extract_approval_events):
            baseline = assess(analyze_deal(deal), deal, expected)
        start = time.perf_counter()
        if args.rules_only:
            with patch("app.state.extract_events", extract_approval_events):
                result = analyze_deal(deal)
        else:
            result = analyze_deal(deal)
        actual = assess(result, deal, expected)
        row = {
            "case_id": case_id,
            "expected": expected,
            "actual": actual,
            "baseline": baseline,
            "elapsed_ms": round((time.perf_counter() - start) * 1000)
        }
        rows.append(row)
        print(
            f"{case_id}: expected={expected}, "
            f"actual={actual['action']}, "
            f"{'PASS' if actual['correct'] else 'FAIL'}",
            flush=True
        )
    n = len(rows)
    correct = sum(row["actual"]["correct"] for row in rows)
    baseline_correct = sum(row["baseline"]["correct"] for row in rows)
    evidence_ok = sum(row["actual"]["evidence_ok"] for row in rows)
    failures = sum(row["actual"]["analysis_failed"] for row in rows)
    pairs = [
        ("D06", "D07"),
        ("D08", "D09"),
        ("D09", "D10"),
        ("A01", "A02")
    ]
    indexed = {
        row["case_id"]: row
        for row in rows
    }
    eligible = [
        (a, b)
        for a, b in pairs
        if a in indexed and b in indexed
    ]
    pair_pass = sum(
        indexed[a]["actual"]["correct"]
        and indexed[b]["actual"]["correct"]
        for a, b in eligible
    )
    report = {
        "mode": "rules_only" if args.rules_only else "hybrid_live_requested",
        "dataset": "self_authored_synthetic_not_official_arena",
        "cases": n,
        "correct": correct,
        "accuracy": correct / n if n else None,
        "baseline_correct": baseline_correct,
        "evidence_checks_passed": evidence_ok,
        "analysis_failures": failures,
        "paired_contrasts_passed": pair_pass,
        "paired_contrasts_total": len(eligible),
        "results": rows
    }
    path = Path(__file__).resolve().parent / (
        "results-rules.json"
        if args.rules_only
        else "results-local.json"
    )
    path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )
    print(
        f"Action accuracy: {correct}/{n} | "
        f"Rules baseline: {baseline_correct}/{n} | "
        f"Paired contrasts: {pair_pass}/{len(eligible)} | "
        f"Failed analyses: {failures}"
    )
    print(path)
if __name__ == "__main__":
    main()