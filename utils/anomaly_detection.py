
def detect_anomalies(df):

    df = df.copy()

    expenses = df[df["type"] == "debit"]

    df["is_anomaly"] = False

    if len(expenses) < 4:
        return df, None

    # Calculate quartiles
    q1 = expenses["amount"].quantile(0.25)
    q3 = expenses["amount"].quantile(0.75)

    # Calculate Interquartile Range
    iqr = q3 - q1

    # Calculate unusual payment threshold
    upper_limit = q3 + (1.5 * iqr)

    # Identify unusual transactions
    df["is_anomaly"] = (
        (df["type"] == "debit")
        & (df["amount"] > upper_limit)
    )

    return df, upper_limit
