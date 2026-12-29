import re

URL_PATTERN = r"https?://\S+"
EMAIL_PATTERN = r"[\w.+-]+@[\w-]+(\.[\w-]+)+"
UPI_PATTERN = r"[\w.-]+@[\w-]+"
# (?<!\d) and (?!\d): do not cut a phone number out of a longer number
PHONE_PATTERN = r"(?<!\d)(\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"
NUMBER_PATTERN = r"\d(?:[\s-]?\d){8,17}"                      # account, card, Aadhaar-like
OTP_AFTER = r"(?i)((?:otp|ओटीपी)\D{0,20}?)\b\d{4,8}\b"         # "OTP is 123456"
OTP_BEFORE = r"(?i)\b\d{4,8}\b(?=\D{0,20}?(?:otp|ओटीपी))"      # "123456 is your OTP"


def redact(text):
    # order matters: the more specific pattern goes first
    text = re.sub(URL_PATTERN, "<URL>", text)
    text = re.sub(EMAIL_PATTERN, "<EMAIL>", text)
    text = re.sub(UPI_PATTERN, "<UPI>", text)
    text = re.sub(PHONE_PATTERN, "<PHONE>", text)
    text = re.sub(NUMBER_PATTERN, "<NUMBER>", text)
    text = re.sub(OTP_AFTER, r"\1<OTP>", text)
    text = re.sub(OTP_BEFORE, "<OTP>", text)
    return text


DEVANAGARI = re.compile(r"[\u0900-\u097F]")


def is_devanagari(text):
    letters = [c for c in text if c.isalpha()]  # keep only letters
    if not letters:
        return False
    dev = sum(1 for c in letters if DEVANAGARI.match(c))
    return dev / len(letters) > 0.5


if __name__ == "__main__":
    tests = [
        "Call 9876543210 now or open https://sbi-kyc.example.com/verify",
        "Pay rahul.k@okaxis or mail help@sbi.co.in",
        "Card 4111 1111 1111 1111, phone +91 98765 43210, paid Rs 850",
        "Your OTP is 482913. Account 5326987654321098",
        "482913 is your OTP",
        "आपका ओटीपी 4829 है",
    ]
    for t in tests:
        print(redact(t))