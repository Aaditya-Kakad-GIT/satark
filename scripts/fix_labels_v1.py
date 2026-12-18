import pandas as pd

D = "/home/aadi/data/satark/processed/"

for name in ["train", "val"]:
    df = pd.read_csv(D + f"{name}_split_v1.csv")

    # rows that are the "Amazon parcel hold" template
    is_template = df["text"].str.contains("Amazon se bol raha hoon. Aapka parcel hold hai, clearance charge ₹499 dena hoga.", case=False)   # BLANK 1
    print(name, "rows to fix:", is_template.sum())
    print(df[is_template]["scam_type"].value_counts(dropna=False))

    df.loc[is_template, "scam_type"] = "courier_customs"                   # BLANK 2
    df.to_csv(D + f"{name}_split_v1_clean.csv", index=False)
    print(df[is_template]["label"].value_counts())