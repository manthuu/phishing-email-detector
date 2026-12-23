import pandas as pd


def load_data(path="data/Phishing_Email.csv"):
    df = pd.read_csv(path)
    df = df[["Email Text", "Email Type"]]
    df.columns = ["text", "label"]
    df["label"] = df["label"].map({"Safe Email": 0, "Phishing Email": 1})
    df = df.dropna()
    df["text"] = df["text"].str.strip()
    df = df[df["text"] != ""]
    df = df.drop_duplicates(subset="text")
    return df.reset_index(drop=True)
if __name__ == "__main__":
    df = load_data()
    print(df.shape)
    print(df["label"].value_counts())