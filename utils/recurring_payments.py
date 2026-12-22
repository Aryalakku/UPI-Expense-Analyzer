
import pandas as pd


def detect_recurring_payments(df):

    columns = [
        "merchant",
        "category",
        "average_amount",
        "payment_count",
        "average_interval",
        "frequency",
        "last_payment",
        "estimated_next_payment"
    ]

    expenses = df[
        df["type"] == "debit"
    ].copy()

    if expenses.empty:
        return pd.DataFrame(columns=columns)

    expenses = expenses[
        ~expenses["merchant"].isin([
            "Unknown Merchant",
            "Unknown UPI Merchant",
            "Google Pay",
            "PhonePe",
            "Paytm",
            "Amazon Pay"
        ])
    ]

    results = []

    for merchant, group in expenses.groupby(
        "merchant"
    ):

        group = group.sort_values("date")

        if len(group) < 3:
            continue

        amounts = group["amount"]

        average_amount = amounts.mean()

        if average_amount <= 0:
            continue

        amount_variation = (
            amounts.std() / average_amount
        )

        if amount_variation > 0.15:
            continue

        dates = group["date"].dt.normalize()

        intervals = dates.diff().dt.days.dropna()

        if intervals.empty:
            continue

        average_interval = intervals.mean()

        if intervals.between(5, 9).all():

            frequency = "Weekly"

        elif intervals.between(12, 16).all():

            frequency = "Fortnightly"

        elif intervals.between(25, 35).all():

            frequency = "Monthly"

        else:
            continue

        last_payment = group["date"].max()

        next_payment = (
            last_payment
            + pd.Timedelta(
                days=round(average_interval)
            )
        )

        category = group["category"].mode()

        results.append({
            "merchant": merchant,

            "category": (
                category.iloc[0]
                if not category.empty
                else "Others"
            ),

            "average_amount": round(
                average_amount, 2
            ),

            "payment_count": len(group),

            "average_interval": round(
                average_interval, 1
            ),

            "frequency": frequency,

            "last_payment": last_payment.date(),

            "estimated_next_payment":
                next_payment.date()
        })

    return pd.DataFrame(
        results,
        columns=columns
    )
