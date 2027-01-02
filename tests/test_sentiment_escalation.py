import unittest
from datetime import datetime
from zoneinfo import ZoneInfo
from src.sentiment import analyze_sentiment
from src.escalation import evaluate_escalation, create_escalation_record, is_business_hours, next_business_open

TZ = ZoneInfo("Asia/Kolkata")

class SentimentTests(unittest.TestCase):
    def test_multilingual_positive_and_frustration(self):
        self.assertEqual(analyze_sentiment("Thank you, bagundi").label, "positive")
        self.assertEqual(analyze_sentiment("I am angry, still waiting").label, "frustrated")
    def test_urgent_and_sarcasm(self):
        self.assertEqual(analyze_sentiment("This is urgent").label, "urgent")
        self.assertEqual(analyze_sentiment("Thanks for nothing").label, "sarcastic")
    def test_neutral(self):
        self.assertEqual(analyze_sentiment("Please tell me the order status").label, "neutral")
    def test_confidence_bounded(self):
        self.assertGreaterEqual(analyze_sentiment("bad").confidence, 0)
        self.assertLessEqual(analyze_sentiment("bad").confidence, 1)

class EscalationTests(unittest.TestCase):
    def test_high_risk_duplicate_payment(self):
        s = analyze_sentiment("I was charged twice")
        d = evaluate_escalation("I was charged twice", s, None, datetime(2027,5,3,11,tzinfo=TZ))
        self.assertTrue(d["escalate"])
        self.assertEqual(d["condition"], "high_risk_keyword")
    def test_after_hours_urgent_on_call(self):
        now = datetime(2027,5,3,20,tzinfo=TZ)
        d = evaluate_escalation("urgent please", analyze_sentiment("urgent please"), None, now)
        self.assertEqual(d["queue"], "on_call")
    def test_normal_after_hours_scheduled(self):
        now = datetime(2027,5,3,20,tzinfo=TZ)
        d = evaluate_escalation("bad service", analyze_sentiment("bad service"), None, now)
        self.assertEqual(d["queue"], "next_business_day")
        self.assertEqual(datetime.fromisoformat(d["scheduled_for"]).hour, 9)
    def test_15_minute_timeout(self):
        now = datetime(2027,5,3,11,20,tzinfo=TZ)
        started = datetime(2027,5,3,11,0,tzinfo=TZ)
        d = evaluate_escalation("still waiting", analyze_sentiment("still waiting"), started, now)
        self.assertEqual(d["condition"], "negative_timeout_15m")
    def test_weekend_next_business_open_skips_to_monday(self):
        now = datetime(2027, 5, 8, 20, tzinfo=TZ)  # Saturday
        nxt = next_business_open(now)
        self.assertEqual(nxt.weekday(), 0)
        self.assertEqual(nxt.hour, 9)

    def test_calm_high_risk_still_escalates(self):
        message = "Someone accessed my account without permission"
        decision = evaluate_escalation(message, analyze_sentiment(message), None,
                                       datetime(2027, 5, 3, 11, tzinfo=TZ))
        self.assertTrue(decision["escalate"])
        self.assertEqual(decision["condition"], "high_risk_keyword")

    def test_audit_record_fields(self):
        d = {"escalate":True,"reason":"duplicate payment","condition":"high_risk_keyword","queue":"priority_human_review"}
        record = create_escalation_record(d, "Customer reports duplicate charge", datetime(2027,5,3,11,tzinfo=TZ))
        self.assertEqual(record["activated_condition"], "high_risk_keyword")
        self.assertIn("conversation_summary", record)

if __name__ == "__main__":
    unittest.main()
