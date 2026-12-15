import pandas as pd
from keyword_baseline import score, THRESHOLD, TRAIN

df = pd.read_csv(TRAIN)
df["pred"] = (df["text"].apply(score) >= THRESHOLD).astype(int)   # 1. copy the comparison your report() uses to decide "flagged"

missed = df[(df["label"] == 1) & (df["pred"] == 0)]           # 2 and 3. real scam, but we said safe

print("missed scams:", len(missed))
print(missed["scam_type"].value_counts(dropna=False))
for t in missed["text"].sample(10, random_state=1):
    print("-", t[:150])