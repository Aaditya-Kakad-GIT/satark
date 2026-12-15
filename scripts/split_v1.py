import re
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

TRAIN = "/home/aadi/data/satark/processed/messages_train_v1.csv"
df = pd.read_csv(TRAIN)

def fingerprint(text):
    t = text.lower()                         # 1. make lowercase
    t = re.sub(r"https?://\S+|\b\w+\.(com|in|ly)\S*", "URL", t)
    t = re.sub(r"\d", "0", t)            # 2. every digit becomes what?
    t = re.sub(r"\s+", " ", t).strip()
    return t

df["fp"] = df["text"].apply(fingerprint)     # 3. run the function on every row

# one group id per fingerprint
df["group"] = df["fp"].astype("category").cat.codes

splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
train_idx, val_idx = next(splitter.split(df, groups=df["group"]))   # 4. which column?

train, val = df.iloc[train_idx], df.iloc[val_idx]

print("rows:", len(train), len(val))
print("groups:", df["group"].nunique(), "of", len(df), "rows")
print("overlap:", len(set(train["group"]) & set(val["group"])))

OUT = "/home/aadi/data/satark/processed/"
train.to_csv(OUT + "train_split_v1.csv", index=False)   # True or False? think: do we want the old row numbers saved as a column?
val.to_csv(OUT + "val_split_v1.csv", index=False)

print("scam share train:", train["label"].mean().round(3))
print("scam share val:", val["label"].mean().round(3))