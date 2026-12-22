
import pandas as pd
import random
from pathlib import Path

random.seed(42)

merchants = {
    "Swiggy": (100, 800),
    "Zomato": (150, 1000),
    "Uber": (80, 500),
    "Rapido": (50, 300),
    "Amazon": (300, 3000),
    "Flipkart": (200, 2500),
    "DMart": (200, 2000),
    "Blinkit": (100, 1200),
    "Electricity Bill": (500, 1500),
    "Jio Recharge": (199, 699),
    "Netflix": (149, 649),
    "BookMyShow": (200, 1000),
    "Apollo Pharmacy": (100, 800),
    "Local Cafe": (100, 600)
}

transactions = []

# Generate transactions for six months
dates = pd.date_range(
    start="2026-01-01",
    end=pd.Timestamp.today().normalize()
)

for date in dates:

    # Monthly salary and rent
    if date.day == 1:
        transactions.append([
            date, "Salary", 45000, "Credit"
        ])

        transactions.append([
            date, "House Rent", 10000, "Debit"
        ])

    # Random daily expenses
    for _ in range(random.randint(0, 3)):
        merchant = random.choice(list(merchants))
        low, high = merchants[merchant]
        amount = random.randint(low, high)

        transactions.append([
            date, merchant, amount, "Debit"
        ])

# Add unusual transactions
transactions.extend([
    ["2026-03-15", "Unknown Merchant", 18500, "Debit"],
    ["2026-05-20", "Electronics Store", 22000, "Debit"],
    ["2026-06-10", "Unknown Transfer", 14500, "Debit"]
])

df = pd.DataFrame(
    transactions,
    columns=["Date", "Description", "Amount", "Type"]
)

df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date")

output_dir = Path(__file__).parent / "data"
output_dir.mkdir(exist_ok=True)

df.to_csv(
    output_dir / "sample_transactions.csv",
    index=False
)

print("Sample dataset created successfully!")
print("Total transactions:", len(df))
print(df.head(10))
