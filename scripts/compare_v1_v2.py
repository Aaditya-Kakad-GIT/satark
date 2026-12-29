"""Compare model 1 v1 with the v1 + v2 mix on the private exam. Run from the repo root."""
import sys

import joblib
import pandas as pd

sys.path.insert(0, ".")
from api.check import scam_score

EXAM = sys.argv[1] if len(sys.argv) > 1 else "/home/aadi/data/satark/processed/messages_test_load.csv"
exam = pd.read_csv(EXAM)
v1 = joblib.load("models/tfidf_lr_v1.joblib")
exam["v1"] = v1.predict_proba(exam["redacted_text"])[:, 1] >= 0.5
scored = exam["redacted_text"].map(scam_score)
exam["score"] = scored.str[0]
exam["v2"] = [score >= cutoff for score, cutoff in scored]

for name in ["v1", "v2"]:
    for lang, g in [("ALL", exam)] + list(exam.groupby("language")):
        scam = g["label"].astype(int) == 1
        caught, alarms = (g[name] & scam).sum(), (g[name] & ~scam).sum()
        print(f"{name} {lang:15s} caught {caught}/{scam.sum()}  false alarms {alarms}/{(~scam).sum()}")

print("\nScams v2 still misses (stays on your screen only):")
for r in exam[(exam["label"].astype(int) == 1) & ~exam["v2"]].itertuples():
    print(f"  {r.score:.2f}  v1 {'caught' if r.v1 else 'missed'}  {str(r.redacted_text)[:110]}")
