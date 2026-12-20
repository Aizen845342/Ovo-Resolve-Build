from app.models import Deal, Decision, Results
from app.state import make_deal_state
from app.decide import decide_from_state


def analyze_deal(deal: Deal) -> Results:
    try:
        state = make_deal_state(deal)
        decision = decide_from_state(state)

        return Results(
            deal_id=deal.deal_id,
            decision=decision,
            state=state
        )

    except Exception:
        return Results(
            deal_id=deal.deal_id,
            decision=Decision(
                action="review",
                reason="Analysis failed. Human review required."
            ),
            state=None
        )