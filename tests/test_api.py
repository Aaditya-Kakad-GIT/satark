import pytest
from fastapi.testclient import TestClient

from api.check import verdict
from api.main import app

client = TestClient(app)


@pytest.mark.parametrize("score, band", [
    (0.85, "High"), (0.849, "Medium"), (0.5, "Medium"), (0.499, "Low"),
])
def test_verdict_bands(score, band):
    assert verdict(score)[1] == band


def test_scam_message():
    r = client.post("/v1/check", json={
        "text": "Your SBI account is blocked. Update KYC now at http://sbi-kyc.example.com"})
    assert r.status_code == 200
    body = r.json()
    assert body["confidence"] != "Low"
    assert body["scam_type"] == "kyc_bank_update"
    assert "Do not open the link." in body["next_steps"]
    assert "1930" in body["disclaimer"]


def test_normal_message():
    body = client.post("/v1/check", json={"text": "Lunch at 2?"}).json()
    assert body["confidence"] == "Low"
    assert body["scam_type"] is None


@pytest.mark.parametrize("text", ["", "a" * 2001])
def test_bad_length_is_rejected(text):
    assert client.post("/v1/check", json={"text": text}).status_code == 422


@pytest.mark.parametrize("text", [
    "Out for delivery: your Flipkart package will be delivered today. Pay Rs 495 by cash or UPI.",
    "Payment of Rs 299 received for your Airtel mobile. Thank you.",
])
def test_genuine_alerts_are_not_flagged(text):
    assert client.post("/v1/check", json={"text": text}).json()["confidence"] == "Low"


def test_hindi_scam_is_flagged():
    body = client.post("/v1/check", json={
        "text": "आपका बिजली कनेक्शन आज रात काट दिया जाएगा। तुरंत 9000000000 पर कॉल करें।"}).json()
    assert body["confidence"] != "Low"


def test_health_answers_without_database():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
