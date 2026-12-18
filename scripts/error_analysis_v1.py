import joblib
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

D = "/home/aadi/data/satark/processed/"
MODEL = "/home/aadi/projects/satark/models/tfidf_lr_v1.joblib"

train = pd.read_csv(D + "train_split_v1.csv")
val = pd.read_csv(D + "val_split_v1.csv").copy()
print(val.columns.tolist())

# 1. vectorizer + model glued into ONE object, so they get saved and loaded together
model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True),
    LogisticRegression(max_iter=1000, class_weight="balanced"),
)

model.fit(train["text"], train["label"])
print(model.classes_)
val["pred"] = model.predict(val["text"])
val["prob"] = model.predict_proba(val["text"])[:,1]   # BLANK 1: which column is P(scam)?

# 2. mark the two kinds of mistake
val["missed"] = (val["label"] == 1) & (val["pred"] == 0)        # BLANK 2: a missed scam was predicted as...?
val["false_alarm"] = (val["label"] == 0) & (val["pred"] == 1)   # BLANK 3

# 3. where do the mistakes happen?
for col in ["language", "scam_type"]:
    if col not in val.columns:
        print("no column:", col)
        continue
    table = val.groupby(col).agg(
        rows=("label", "size"),
        scams=("label", "sum"),
        missed=("missed", "sum"),
        false_alarms=("false_alarm", "sum"),
    )
    table["miss_rate"] = (table["missed"] / table["scams"]).round(2)
    print(table.sort_values("missed", ascending=False), "\n")

# 4. the 10 worst mistakes = the ones the model was MOST sure about
worst_missed = val[val["missed"]].sort_values("prob", ascending=True).head(5)       # BLANK 4
worst_alarms = val[val["false_alarm"]].sort_values("prob", ascending=False).head(5)  # BLANK 5
worst = pd.concat([worst_missed, worst_alarms])
cols = [c for c in ["text", "language", "scam_type", "label", "prob"] if c in worst.columns]
worst[cols].to_csv(D + "error_analysis_v1.csv", index=False)
pd.set_option("display.max_colwidth", 120)
print(worst[cols])

# 5. save the model, load it back, check it still predicts the same
joblib.dump(model, MODEL)
loaded = joblib.load(MODEL)                                          # BLANK 6
same = (loaded.predict(val["text"]) == val["pred"]).all()
print("reload test passed:", same)