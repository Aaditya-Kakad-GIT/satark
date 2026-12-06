import pandas as pd

base = "/home/aadi/data/satark/real/"
df = pd.read_csv(base + "train_v2.csv")

df = df[~df["id"].isin([53, 54, 66, 67])]
df["is_synthetic"] = df["id"].isin([61, 62, 63, 64, 65])
df["note"] = ""
df.loc[df["id"].isin([55, 56, 60]), "note"] = "data origin unknown"

df.to_csv(base + "train_v3.csv", index=False)
print(len(df))
print(df["label"].value_counts())