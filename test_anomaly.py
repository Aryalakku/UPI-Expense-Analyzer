
import pandas as pd

from utils.preprocessing import clean_data
from utils.categorization import add_categories
from utils.anomaly_detection import detect_anomalies

df = pd.read_csv("data/sample_transactions.csv")

df = clean_data(df)
df = add_categories(df)

df, threshold = detect_anomalies(df)

anomalies = df[df["is_anomaly"]]

print("ANOMALY DETECTION RESULTS")

print(f"\nTotal transactions: {len(df)}")

if threshold is not None:
    print(f"Unusual payment threshold: Rs.{threshold:.2f}")

print(f"Unusual transactions: {len(anomalies)}")

print("\nUNUSUAL PAYMENTS:")

print(
    anomalies[
        ["date", "description", "amount", "category"]
    ].to_string(index=False)
)

print("\nAnomaly detection completed successfully!")
