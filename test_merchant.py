
import pandas as pd

from utils.preprocessing import clean_data
from utils.merchant_parser import add_merchants

df = pd.read_csv("data/sample_transactions.csv")

df = clean_data(df)
df = add_merchants(df)

print(df[
    ["description", "merchant", "amount"]
].head(20).to_string(index=False))

print("\nMERCHANT COUNTS:")

print(df["merchant"].value_counts())

print("\nMerchant identification completed!")
