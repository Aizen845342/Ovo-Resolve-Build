from app.models import Deal, Deal_state
from app.extract import extract_events
from app.schedule import calculate_schedule
def make_deal_state(deal: Deal) -> Deal_state:
    state = Deal_state(
        deal_id=deal.deal_id,
        schedule=calculate_schedule(deal)
    )
    sorted_messages = sorted(
        deal.messages,
        key=lambda msg: msg.timestamp
    )
    for msg in sorted_messages:
        if msg.timestamp > deal.currenttime:
            continue
        for event in extract_events(msg):
            state.evidence.append(event)
            if event.event_type == "approval_pending":
                state.approval_state = "approval_pending"
            elif event.event_type == "approval_granted":
                state.approval_state = "approval_granted"
            elif event.event_type == "deal_cancelled":
                state.cancelled = True
            elif event.event_type == "contact_hold":
                state.contact_hold = True
            elif event.event_type == "choice_requested":
                state.choice_state = "requested"
                state.choice_value = None
                state.can_share_choice = False
            elif (
                event.event_type == "choice_authorized"
                and state.choice_state == "requested"
            ):
                state.choice_state = "authorized"
            elif (
                event.event_type == "choice_confirmed"
                and state.choice_state in (
                    "requested",
                    "authorized",
                    "confirmed"
                )
                and isinstance(event.value, str)
            ):
                state.choice_state = "confirmed"
                state.choice_value = event.value
                state.can_share_choice = (
                    msg.audience == "shared"
                    or deal.policy.allow_disclosure_choice
                )
    return state
def make_approval_state(deal: Deal) -> str:
    return make_deal_state(deal).approval_state