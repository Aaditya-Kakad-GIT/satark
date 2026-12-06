import pandas as pd

base = "/home/aadi/data/satark/real/"
train = pd.read_csv(base + "train_v2.csv")
test = pd.read_csv(base + "test_v0.csv")

print(len(train), len(test))
print(len(set(train["text"]) & set(test["text"])))