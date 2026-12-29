"""Train model 1 v2 on the old made-up data plus real messages.

Run from the repo root:  python scripts/train_v2.py OLD_TRAIN.csv REAL_TRAIN.csv
"""
import re
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union

sys.path.insert(0, ".")
from api.redact import redact

MADE_UP, REAL = 0.3, 3.0   # how much each old message counts

# keeps whole Hindi words: the default pattern cuts बिजली into ब + जल
WORDS = r"<\w+>|[\w\u0900-\u0963\u0966-\u0DFF\u200c\u200d]+"


def clean(text):
    return redact(re.sub(r"hxxps?://", "https://", str(text)))


old = pd.read_csv(sys.argv[1])
real = pd.read_csv(sys.argv[2])   # already redacted; has a weight per row

text = pd.concat([real["text"], old["text"].map(clean)])
label = pd.concat([real["label"], old["label"]])
# ds3 does not say whether it is real, so it counts as made-up
old_is_real = (old["is_synthetic"] != True) & (old["source"] != "ds3")
weight = np.concatenate([real["weight"], np.where(old_is_real, REAL, MADE_UP)])

model = make_pipeline(
    make_union(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True),
        TfidfVectorizer(token_pattern=WORDS, ngram_range=(1, 2), min_df=2, sublinear_tf=True),
    ),
    LogisticRegression(C=10, class_weight="balanced", max_iter=3000),
)
model.fit(text, label, logisticregression__sample_weight=weight)
joblib.dump(model, "models/tfidf_lr_v2.joblib", compress=3)
print("trained on", len(text), "messages")
