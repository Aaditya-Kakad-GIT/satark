import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

D = "/home/aadi/data/satark/processed/"

train = pd.read_csv(D + "train_split_v1.csv")
val = pd.read_csv(D + "val_split_v1.csv")

# 1. keep only the rows that have a scam_type
train =  train.dropna(subset=("scam_type",))  # BLANK 1
val =    val.dropna(subset=("scam_type",)) # BLANK 1, same idea
print(train["scam_type"].value_counts())

# 2. same kind of pipeline as before, but the target is the scam type
model =  make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True),
    LogisticRegression(max_iter=1000, class_weight="balanced"),
)  
model.fit(train["text"], train["scam_type"])   # BLANK 3

# # 3. a report for every type
# pred = model.predict(val["text"])
# print(classification_report(val["scam_type"], pred, zero_division=0))
# print(pd.crosstab(val["scam_type"], pred))

# pd.set_option("display.max_colwidth", 300)
# rows = val[(val["scam_type"] == "prize_lottery") & (pred == "courier_customs")]
# print(rows["text"])
pd.set_option("display.max_colwidth", 300)
hits = train[train["text"].str.contains("clearance charge", case=False)]
print(hits["scam_type"].value_counts())
real_hits = hits[["scam_type","text"]]
print(real_hits.sort_values("scam_type"))