# import pandas as pd

# def check(path, label_col="label"):
#     if path.endswith(".parquet"):
#         df = pd.read_parquet(path)
#     else:
#         df = pd.read_csv(path)

#     print(path)
#     print("rows:", len(df))
#     print("duplicates:", df.duplicated().sum())
#     print("columns:", list(df.columns))
#     if label_col in df.columns:
#         print(df[label_col].value_counts())
#     print()

# base = "/home/aadi/data/satark/raw/"

# check(base + "indian-scam-sms-synthetic-audited/data/synthetic_audited.csv")
# check(base + "scam_ham_india_14_languages/data/train-00000-of-00001.parquet")
# check(base + "scam_ham_india_14_languages/data/test-00000-of-00001.parquet")
# check(base + "Indian_Cyber_Scam_PhoneCall_Hinglish_Dataset/India_Cyber_Scam_Hinglish_Dataset.csv")

import pandas as pd

base = "/home/aadi/data/satark/raw/"
df = pd.read_csv(base + "Indian_Cyber_Scam_PhoneCall_Hinglish_Dataset/India_Cyber_Scam_Hinglish_Dataset.csv")

print(df["scam_category"].unique())
print(df["language_style"].unique())

print("LABEL 1:")
print(df[df["label"] == 1]["text"].head(3).to_string())
print("LABEL 0:")
print(df[df["label"] == 0]["text"].head(3).to_string())
# print("LABEL 1:")
# print(df[df["label"] == 1]["text"].head(3).to_string())

# print("LABEL 0:")
# print(df[df["label"] == 0]["text"].head(3).to_string())