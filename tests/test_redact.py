import pytest

from api.redact import redact


@pytest.mark.parametrize("text, secret, tag", [
    ("Open https://sbi-kyc.example.com/verify now", "sbi-kyc", "<URL>"),
    ("Mail help@sbi.co.in", "help@sbi", "<EMAIL>"),
    ("Pay rahul.k@okaxis today", "rahul.k", "<UPI>"),
    ("Call +91 98765 43210", "43210", "<PHONE>"),
    ("Card 4111 1111 1111 1111", "4111", "<NUMBER>"),
    ("Your OTP is 482913", "482913", "<OTP>"),
    ("482913 is your OTP", "482913", "<OTP>"),
    ("आपका ओटीपी 4829 है", "4829", "<OTP>"),
])
def test_private_details_are_hidden(text, secret, tag):
    clean = redact(text)
    assert secret not in clean
    assert tag in clean


def test_small_amounts_stay():
    assert redact("Paid Rs 850") == "Paid Rs 850"
