
import pandas as pd

from utils.preprocessing import clean_data
from utils.categorization import add_categories

df = pd.read_csv("data/sample_transactions.csv")

df = clean_data(df)

df = add_categories(df)

print("CATEGORIZED TRANSACTIONS:")

print(
    df[["description", "amount", "category"]]
    .head(20)
    .to_string(index=False)
)

print("\nCATEGORY COUNTS:")

print(df["category"].value_counts())

print("\nTOTAL SPENDING BY CATEGORY:")

expenses = df[df["type"] == "debit"]

print(
    expenses.groupby("category")["amount"]
    .sum()
    .sort_values(ascending=False)
)

print("\nCategorization completed successfully!")
