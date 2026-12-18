import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator
from sklearn.model_selection import GroupShuffleSplit
import joblib

D = "/home/aadi/data/satark/processed/"

# 1. load the cleaned files, keep only rows that have a scam_type
train = pd.read_csv(D + "train_split_v1_clean.csv")
val = pd.read_csv(D + "val_split_v1_clean.csv")
train = train.dropna(subset=["scam_type"])
val = val.dropna(subset=["scam_type"])
print(train["scam_type"].value_counts())

# 2. train the type model
model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True),
    LogisticRegression(max_iter=1000, class_weight="balanced"),
)
model.fit(train["text"], train["scam_type"])

# 3. report per type
pred = model.predict(val["text"])
print(classification_report(val["scam_type"], pred, zero_division=0))
print(pd.crosstab(val["scam_type"], pred))


# 4. is the confidence honest?
def confidence_table(m, df):
    probs = m.predict_proba(df["text"])
    out = df.copy()
    out["conf"] = probs.max(axis=1)
    out["right"] = (m.predict(df["text"]) == df["scam_type"])
    out["bin"] = pd.cut(out["conf"], [0, 0.5, 0.7, 0.9, 1.0])
    table = out.groupby("bin", observed=True).agg(
        rows=("right", "size"),
        avg_conf=("conf", "mean"),
        accuracy=("right", "mean"),
    )
    return table.round(2)


print("CONFIDENCE (all of val)")
print(confidence_table(model, val))

# 5. split val into two halves, by group
splitter = GroupShuffleSplit(n_splits=1, test_size=0.5, random_state=42)
a_idx, b_idx = next(splitter.split(val, groups=val["group"]))
val_a, val_b = val.iloc[a_idx], val.iloc[b_idx]
print("overlap:", len(set(val_a["group"]) & set(val_b["group"])))

# 6. learn the correction on half A only
calibrated = CalibratedClassifierCV(FrozenEstimator(model), method="sigmoid")
calibrated.fit(val_a["text"], val_a["scam_type"])

# 7. check on half B, before and after
print("BEFORE (half B)")
print(confidence_table(model, val_b))
print("AFTER (half B)")
print(confidence_table(calibrated, val_b))



# 8. final calibrator: learn from ALL of val, then save it
final = CalibratedClassifierCV(FrozenEstimator(model), method="sigmoid")
final.fit(val["text"], val["scam_type"])
joblib.dump(final, "/home/aadi/projects/satark/models/scam_type_v2.joblib")

# 9. run both models on the exam set
exam = pd.read_csv(D + "messages_test_load.csv")
m1 = joblib.load("/home/aadi/projects/satark/models/tfidf_lr_v1.joblib")
exam["is_scam"] = m1.predict(exam["redacted_text"])

scams = exam[exam["is_scam"] == 1].copy()
probs = final.predict_proba(scams["redacted_text"])
scams["pred_type"] = final.predict(scams["redacted_text"])
scams["conf"] = probs.max(axis=1).round(2)
print(scams[["language", "scam_type", "pred_type", "conf"]])