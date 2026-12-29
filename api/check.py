import joblib
from api.redact import redact
from api.explain import explain,  DISCLAIMER

lang_model = joblib.load("models/language_v1.joblib")
m1 = joblib.load("models/tfidf_lr_v1.joblib")
m2 = joblib.load("models/scam_type_v2.joblib")

def verdict(score):
    if score >= 0.85:
        return "Likely scam", "High"
    if score >= 0.5:
        return "Suspicious", "Medium"
    return "No known scam pattern found", "Low"

def check(message):
    clean = redact(message)
    language = lang_model.predict([message])[0]

    score = float(m1.predict_proba([clean])[0][1])   # [1] = the "scam" column
    result, band = verdict(score)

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