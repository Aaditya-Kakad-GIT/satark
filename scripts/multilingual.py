import pandas as pd

base = "/home/aadi/data/satark/real/"
df = pd.read_csv(base + "test_multilingual.csv")
train = pd.read_csv(base + "train_v3.csv")
test0 = pd.read_csv(base + "test_v0.csv")

marathi_ids = [1, 2, 3, 4, 5, 11, 12, 13, 14, 15]
df["language"] = df["id"].apply(lambda i: "marathi" if i in marathi_ids else "hindi_hinglish")

print(len(df))
print(df["label"].value_counts())
print(df["language"].value_counts())
print(len(set(df["text"]) & set(train["text"])))
print(len(set(df["text"]) & set(test0["text"])))

df.to_csv(base + "test_multilingual_v1.csv", index=False)