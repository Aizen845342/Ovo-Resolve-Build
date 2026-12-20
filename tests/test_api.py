import unittest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


class TestAPI(unittest.TestCase):

    def setUp(self):
        self.deal = {
            "deal_id": "1",
            "brand_name": "Nova",
            "creator_name": "Alex",
            "currenttime": "2026-12-20T04:00:00Z",
            "policy": {},
            "messages": [
                {
                    "content": "Approval pending",
                    "timestamp": "2026-12-19T12:00:00Z",
                    "msg_id": "1",
                    "sender_id": "brand1",
                    "sender_role": "brand",
                    "audience": "shared"
                }
            ]
        }

    def test_health(self):
        response = client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "running")

    def test_analyze(self):
        response = client.post("/api/analyze", json=self.deal)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["decision"]["action"],
            "wait"
        )

    def test_approval_granted(self):
        self.deal["messages"][0]["content"] = "Approval granted"

        response = client.post("/api/analyze", json=self.deal)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["decision"]["action"],
            "proceed"
        )

    def test_cancelled_deal(self):
        self.deal["messages"][0]["content"] = "Deal cancelled"

        response = client.post("/api/analyze", json=self.deal)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["decision"]["action"],
            "cancel"
        )

    def test_contact_hold(self):
        self.deal["messages"][0]["content"] = "Do not contact"

        response = client.post("/api/analyze", json=self.deal)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["decision"]["action"],
            "pause"
        )

    def test_invalid_input(self):
        response = client.post("/api/analyze", json={})

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()