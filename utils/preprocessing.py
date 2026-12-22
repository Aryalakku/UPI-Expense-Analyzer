
import pandas as pd


def clean_data(df):

    df = df.copy()

    # Standardize column names
    df.columns = df.columns.str.strip().str.lower()

    # Check required columns
    required_columns = [
        "date", "description", "amount", "type"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Convert date column
    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    # Clean descriptions
    df["description"] = (
        df["description"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    # Remove currency symbols and commas
    df["amount"] = (
        df["amount"]
        .astype(str)
        .str.replace(r"[₹,\s]", "", regex=True)
    )

    # Convert amount to numeric
    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    # Standardize transaction type
    df["type"] = (
        df["type"]
        .astype(str)
        .str.strip()
        .str.lower()
        .replace({
            "dr": "debit",
            "cr": "credit"
        })
    )

    # Remove invalid records
    df = df.dropna(subset=["date", "amount"])

    df = df[
        df["type"].isin(["debit", "credit"])
    ].copy()

    # Convert amounts to positive values
    df["amount"] = df["amount"].abs()

    df = df[df["amount"] > 0].copy()

    # Extract month
    df["month"] = (
        df["date"].dt.to_period("M").astype(str)
    )

    # Extract day of the week
    df["day"] = df["date"].dt.day_name()

    # Sort transactions by date
    df = df.sort_values("date")

    return df.reset_index(drop=True)
