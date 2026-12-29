import re

import joblib
from api.redact import redact
from api.explain import explain,  DISCLAIMER

lang_model = joblib.load("models/language_v1.joblib")
m1_old = joblib.load("models/tfidf_lr_v1.joblib")   # trained mostly on made-up messages, 14 languages
m1_new = joblib.load("models/tfidf_lr_v2.joblib")   # also trained on real messages, mostly English
m2 = joblib.load("models/scam_type_v2.joblib")

INDIC = re.compile(r"[\u0900-\u0DFF]")   # Hindi, Marathi, Bengali, Tamil and other Indian scripts


def scam_score(clean):
    """Return (score, cut-off for "Suspicious") for a redacted message."""
    # v2 saw almost no real Hindi or Marathi, so those scripts stay on v1 for now
    # v2's cut-off is lower because missing a scam is worse than a false alarm
    model, cutoff = (m1_old, 0.5) if INDIC.search(clean) else (m1_new, 0.4)
    return float(model.predict_proba([clean])[0][1]), cutoff   # [1] = the "scam" column


def verdict(score, cutoff=0.5):
    if score >= 0.85:
        return "Likely scam", "High"
    if score >= cutoff:
        return "Suspicious", "Medium"
    return "No known scam pattern found", "Low"

def check(message):
    clean = redact(message)
    language = lang_model.predict([message])[0]

    score, cutoff = scam_score(clean)
    result, band = verdict(score, cutoff)

    scam_type = None
    if band != "Low":
        probs = m2.predict_proba([clean])[0]
        if probs.max() >= 0.5:
            scam_type = str(m2.classes_[probs.argmax()])
        else:
            scam_type = "not sure which kind of scam"

    explanation, next_steps = explain(clean, scam_type, band)

    return {
        "language": str(language),
        "verdict": result,
        "confidence": band,
        "scam_type": scam_type,
        "explanation": explanation,
        "next_steps": next_steps,
        "disclaimer": DISCLAIMER,
    }


if __name__ == "__main__":
    print(check("Your SBI account is blocked. Update KYC now at http://sbi-kyc.example.com"))