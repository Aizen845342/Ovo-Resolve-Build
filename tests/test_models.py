import unittest
from app.models import Msg
from pydantic import ValidationError
class TestMsgModel(unittest.TestCase):
    def test_valid_msg(self):
        msg = Msg(
            content="Hello",
            timestamp="2024-06-06T12:00:00+00:00",
            msg_id="1",
            sender_id="user1",
            sender_role="brand",
            audience="shared"
        )
        self.assertEqual(msg.content, "Hello")
    def invalid_sender_role(self):
        with self.assertRaises(ValidationError):
            Msg(
                content="Hello",
                timestamp="2024-06-06T12:00:00+00:00",
                msg_id="1",
                sender_id="user1",
                sender_role="invalid_role",
                audience="shared"
              )
        return self.sender_role not in ["brand", "creator", "manager"]