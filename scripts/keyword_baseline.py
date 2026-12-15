import re
import pandas as pd

EXAM = "/home/aadi/data/satark/processed/messages_test_load.csv"
TRAIN = "/home/aadi/data/satark/processed/messages_train_v1.csv"
THRESHOLD = 1

# (name, pattern, points). Devanagari terms have no \b, because \b is unreliable there.
RULES = [
    ("link",        re.compile(r"https?://|www\.|bit\.ly|tinyurl", re.I), 1),
    ("install_app", re.compile(r"\b(install|download|apk|anydesk|teamviewer)\b", re.I), 2),
    ("threat",      re.compile(r"\b(arrest|police|cbi|court|warrant|legal action|blocked|suspended|jail)\b|गिरफ्तार|पुलिस|अटक", re.I), 1),
    ("urgency",     re.compile(r"\b(urgent|immediately|today|last chance|expires?|expired)\b|तुरंत|आज ही|लगेच", re.I), 1),
    ("ask_secret",  re.compile(r"\b(otp|pin|password|cvv|aadhaar)\b|ओटीपी|पासवर्ड", re.I), 2),
    ("prize",       re.compile(r"\b(prize|lottery|winner|won|reward|cashback)\b|लॉटरी|इनाम|बक्षीस", re.I), 1),
    ("kyc",         re.compile(r"\bkyc\b|केवाईसी", re.I), 1),
    ("job",         re.compile(r"\b(part[- ]time|work from home|per day|daily task)\b", re.I), 1),
    ("loan",        re.compile(r"\b(instant loan|loan approved|pre-approved)\b|लोन|कर्ज", re.I), 1),
    ("fee",         re.compile(r"\b(processing|registration|customs|clearance) fee\b", re.I), 1),
    ("electricity", re.compile(r"\b(electricity|bijli|msedcl)\b.{0,60}\b(disconnect|cut|tonight|overdue)\b", re.I | re.S), 1),
]

# sentences like "Never share your OTP" are removed before the scam rules run
SAFE_LINE = re.compile(r"(do not|don't|never)\s+share|शेयर\s+न\s+करें|शेअर\s+करू\s+नका", re.I)
DO_NOT_SHARE = re.compile(r"(do not|don't|never)\s+share|शेयर\s+न\s+करें|शेअर\s+करू\s+नका", re.I)


def score(text):
    total = 0
    sentences = re.split(r"(?<=[.!?।])\s+", str(text))
    kept = [s for s in sentences if not SAFE_LINE.search(s)]
    cleaned = " ".join(kept)
    for name, pattern, points in RULES:
        if pattern.search(cleaned):
            total += points
    if DO_NOT_SHARE.search(str(text)):
        total -= 1
    return total


def report(df, text_col, title):
    pred = df[text_col].map(lambda t: 1 if score(t) >= THRESHOLD else 0)
    label = df["label"].astype(int)
    caught = int(((pred == 1) & (label == 1)).sum())
    false_alarm = int(((pred == 1) & (label == 0)).sum())
    missed = int(((pred == 0) & (label == 1)).sum())
    correct = int(((pred == 0) & (label == 0)).sum())
    precision = caught / (caught + false_alarm) if caught + false_alarm else 0.0
    recall = caught / (caught + missed) if caught + missed else 0.0
    print(f"{title}: rows={len(df)} caught={caught} false_alarm={false_alarm} "
          f"missed={missed} correct={correct} precision={precision:.2f} recall={recall:.2f}")

if __name__ == "__main__":
    exam = pd.read_csv(EXAM)
    report(exam, "redacted_text", "EXAM")
    for lang, group in exam.groupby("language"):
        report(group, "redacted_text", f"  exam / {lang}")
    train = pd.read_csv(TRAIN)
    report(train, "text", "TRAIN")