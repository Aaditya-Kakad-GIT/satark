import pandas as pd

base = "/home/aadi/data/satark/raw/"
train = pd.read_parquet(base + "scam_ham_india_14_languages/data/train-00000-of-00001.parquet")
test = pd.read_parquet(base + "scam_ham_india_14_languages/data/test-00000-of-00001.parquet")

print(len(set(train["text"]) & set(test["text"])))