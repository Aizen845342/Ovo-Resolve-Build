import unittest
from app.models import Msg
from app.extract import extract_approval_events
from app.models import Deal, manage_deal
from app.state import make_approval_state
from app.decide import make_decision

class TestExtractApprovalEvents(unittest.TestCase):
    def test_pending_approval(self):
        msg = Msg(
            content="Approval pending",
            timestamp="2024-06-01T12:00:00Z",
            msg_id="1",
            sender_id="brand1",
            sender_role="brand",
            audience="shared"
        )
        events = extract_approval_events(msg)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].event_type, "approval_pending")
    def test_construct_deal(self):
        msg = Msg(
            content="Approval pending",
            timestamp="2024-06-01T12:00:00Z",
            msg_id="1",
            sender_id="brand1",
            sender_role="brand",
            audience="shared"
        )
        msg2 = Msg(
            content="Approval granted",
            timestamp="2024-06-01T13:00:00Z",
            msg_id="2",
            sender_id="brand1",
            sender_role="brand",
            audience="shared"
        )
        deal = Deal(
            deal_id="1",
            brand_name="brand1",
            creator_name="creator1",
            messages=[msg, msg2],
            currenttime="2024-06-01T14:00:00Z",
            policy=manage_deal()
        )
        self.assertEqual(make_approval_state(deal), "approval_granted")
    def test_pending_decision(self):
        msg = Msg(
            content="Approval pending",
            timestamp="2024-06-01T12:00:00Z",
            msg_id="1",
            sender_id="brand1",
            sender_role="brand",
            audience="shared"
        )
        deal = Deal(
            deal_id="1",
            brand_name="brand1",
            creator_name="creator1",
            messages=[msg],
            currenttime="2024-06-01T14:00:00Z",
            policy=manage_deal()
        )
        decision = make_decision(deal)
        self.assertIsNone(decision.draft)
        self.assertEqual(decision.action, "wait")
        self.assertEqual(decision.reason, "Approval is pending")
        msg2 = Msg(
            content="Approval granted",
            timestamp="2024-06-01T13:00:00Z",
            msg_id="2",
            sender_id="brand1",
            sender_role="brand",
            audience="shared"
        )
        deal.messages.append(msg2)
        decision = make_decision(deal)
        self.assertEqual(decision.action, "proceed")
        self.assertEqual(decision.reason, "Approval has been granted")