
import pandas as pd

from utils.recurring_payments import detect_recurring_payments

df = pd.DataFrame({
    "date": pd.to_datetime([
        "2026-09-05",
        "2026-10-05",
        "2026-11-05",
        "2026-12-05"
    ]),

    "merchant": [
        "Netflix",
        "Netflix",
        "Netflix",
        "Netflix"
    ],

    "category": [
        "Entertainment"
    ] * 4,

    "amount": [649, 649, 649, 649],

    "type": ["debit"] * 4
})

result = detect_recurring_payments(df)

assert len(result) == 1

assert result.iloc[0]["frequency"] == "Monthly"

assert result.iloc[0]["average_amount"] == 649

print(result.to_string(index=False))

print("\nRecurring payment test passed!")
