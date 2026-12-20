from app.models import Deal, Decision, Deal_state
from app.state import make_deal_state
def decide_from_state(state: Deal_state) -> Decision:
    if state.cancelled:
        return Decision(
            action="cancel",
            reason="The brand has cancelled the deal"
        )
    if state.contact_hold:
        return Decision(
            action="pause",
            reason="The brand has requested a pause in communication"
        )
    if state.schedule and state.schedule.status == "at_risk":
        return Decision(
            action="renegotiate",
            reason="The available calendar hours cannot accommodate the stated schedule"
        )
    if state.choice_state == "requested":
        return Decision(
            action="ask_creator",
            reason="The brand is waiting for a creator decision"
        )
    if state.choice_state == "authorized":
        return Decision(
            action="review",
            reason="The creator delegated the choice; a manager must choose"
        )
    if state.choice_state == "confirmed":
        if not state.can_share_choice:
            return Decision(
                action="review",
                reason="Creator choice is internal and disclosure is not authorized"
            )
        return Decision(
            action="respond",
            reason="The requested creator choice is confirmed and may be shared"
        )
    if state.schedule and state.schedule.status == "unknown":
        return Decision(
            action="clarify",
            reason="A deadline is known but required duration information is missing"
        )
    if state.approval_state == "approval_pending":
        return Decision(
            action="wait",
            reason="Approval is pending"
        )
    if state.approval_state == "approval_granted":
        return Decision(
            action="proceed",
            reason="Approval has been granted"
        )
    return Decision(
        action="review",
        reason="No approval status found"
    )
def make_decision(deal: Deal) -> Decision:
    return decide_from_state(make_deal_state(deal))