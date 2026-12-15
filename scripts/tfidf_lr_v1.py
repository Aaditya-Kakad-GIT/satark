import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support

D = "/home/aadi/data/satark/processed/"
train = pd.read_csv(D + "train_split_v1.csv")
val = pd.read_csv(D + "val_split_v1.csv")

vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True)  # 1. letters, not words
X_train = vec.fit_transform(train["text"])   # 2. learn the vocabulary AND convert train
X_val = vec.transform(val["text"])       # 3. convert val using what train already learned

clf = LogisticRegression(max_iter=1000, class_weight="balanced")
clf.fit(X_train, train["label"])     # 4. which column is the answer?
pred = clf.predict(X_val)

def report(y, p, title):
    pr, rc, f1, _ = precision_recall_fscore_support(y, p, average="binary", zero_division=0)
    print(f"{title}: rows={len(y)} precision={pr:.2f} recall={rc:.2f} f1={f1:.2f}")

report(val["label"], pred, "ALL")
for lang, g in val.assign(pred=pred).groupby("language"):
    report(g["label"], g["pred"], lang)

EXAM = D + "messages_test_load.csv"
exam = pd.read_csv(EXAM)
print(exam.columns.tolist())

X_exam = vec.transform(exam["redacted_text"])    # same idea as val: convert only
report(exam["label"], clf.predict(X_exam), "EXAM")

for lang, g in exam.assign(pred=clf.predict(X_exam)).groupby("language"):
    report(g["label"], g["pred"], "EXAM / " + lang)