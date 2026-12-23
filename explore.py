import pandas as pd

df = pd.read_csv("data/Phishing_Email.csv")

print(df.shape)
print(df.columns)
print(df["Email Type"].value_counts())