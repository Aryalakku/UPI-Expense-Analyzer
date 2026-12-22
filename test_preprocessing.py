
import pandas as pd
from utils.preprocessing import clean_data

# Load original dataset
df = pd.read_csv("data/sample_transactions.csv")

print("ORIGINAL DATA:")
print(df.head())

print("\nOriginal dataset shape:", df.shape)

# Clean the dataset
cleaned_df = clean_data(df)

print("\nCLEANED DATA:")
print(cleaned_df.head())

print("\nCleaned dataset shape:", cleaned_df.shape)

print("\nDATA TYPES:")
print(cleaned_df.dtypes)

print("\nMISSING VALUES:")
print(cleaned_df.isnull().sum())

print("\nData preprocessing completed successfully!")
