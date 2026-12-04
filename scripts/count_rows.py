import pandas as pd 
def check(path,label_col = "label"):
    if path.endswith(".parquet"):
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path)
    print(path)
    print(len(df))
    print(df.duplicated().sum())
    print(list(df.columns))

base = "/home/aadi/data/satark/raw/"

check(base + "indian-scam-sms-synthetic-audited/data/synthetic_audited.csv")
check(base + "scam_ham_india_14_languages/data/train-00000-of-00001.parquet")
check(base + "scam_ham_india_14_languages/data/test-00000-of-00001.parquet")
check(base + "Indian_Cyber_Scam_PhoneCall_Hinglish_Dataset/India_Cyber_Scam_Hinglish_Dataset.csv")