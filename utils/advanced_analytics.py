
import pandas as pd


# =====================================
# DAILY SPENDING HEATMAP
# =====================================

def get_spending_heatmap(df):

    expenses = df[
        df["type"] == "debit"
    ].copy()

    if expenses.empty:
        return pd.DataFrame()

    expenses["date"] = (
        expenses["date"].dt.normalize()
    )

    daily = (
        expenses.groupby("date")["amount"]
        .sum()
    )

    all_dates = pd.date_range(
        df["date"].min().normalize(),
        df["date"].max().normalize(),
        freq="D"
    )

    daily = daily.reindex(
        all_dates,
        fill_value=0
    )

    daily = daily.rename_axis(
        "date"
    ).reset_index(name="amount")

    daily["day"] = (
        daily["date"].dt.day_name()
    )

    daily["week"] = (
        daily["date"]
        - pd.to_timedelta(
            daily["date"].dt.weekday,
            unit="D"
        )
    )

    heatmap = daily.pivot(
        index="day",
        columns="week",
        values="amount"
    )

    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    return heatmap.reindex(day_order)


# =====================================
# MONTHLY SPENDING SUMMARY
# =====================================

def get_monthly_summary(df):

    expenses = df[
        df["type"] == "debit"
    ].copy()

    if expenses.empty:
        return pd.DataFrame(
            columns=["month", "amount"]
        )

    expenses["month"] = (
        expenses["date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly = (
        expenses.groupby("month")["amount"]
        .sum()
        .reset_index()
        .sort_values("month")
    )

    return monthly


# =====================================
# MONTHLY COMPARISON
# =====================================

def compare_monthly_spending(df):

    today = pd.Timestamp.today().normalize()

    current_start = today.replace(day=1)

    previous_start = (
        current_start
        - pd.DateOffset(months=1)
    )

    previous_end = min(
        previous_start
        + pd.Timedelta(days=today.day - 1),
        current_start - pd.Timedelta(days=1)
    )

    expenses = df[
        df["type"] == "debit"
    ].copy()

    dates = expenses["date"].dt.normalize()

    current = expenses[
        (dates >= current_start)
        & (dates <= today)
    ]

    previous = expenses[
        (dates >= previous_start)
        & (dates <= previous_end)
    ]

    current_total = current["amount"].sum()

    previous_total = previous["amount"].sum()

    change = current_total - previous_total

    percentage = (
        change / previous_total * 100
        if previous_total > 0
        else None
    )

    return {
        "current_month": current_total,
        "previous_month": previous_total,
        "change": change,
        "percentage": percentage,
        "current_start": current_start,
        "previous_start": previous_start,
        "previous_end": previous_end
    }


# =====================================
# INTELLIGENT SPENDING INSIGHTS
# =====================================

def generate_insights(df):

    insights = []

    expenses = df[
        df["type"] == "debit"
    ].copy()

    if expenses.empty:
        return ["No debit transactions available."]

    total = expenses["amount"].sum()

    # Highest spending category

    categories = (
        expenses.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    if not categories.empty and total > 0:

        top_category = categories.index[0]

        share = categories.iloc[0] / total * 100

        insights.append(
            f"{top_category} is your highest "
            f"spending category, accounting for "
            f"{share:.1f}% of total debits."
        )

    # Highest individual payment

    highest = expenses.loc[
        expenses["amount"].idxmax()
    ]

    insights.append(
        f"Your highest debit transaction was "
        f"₹{highest['amount']:,.2f}."
    )

    # Average daily spending

    days = (
        df["date"].max().normalize()
        - df["date"].min().normalize()
    ).days + 1

    average_daily = total / max(days, 1)

    insights.append(
        f"Your average daily debit amount "
        f"is ₹{average_daily:,.2f} "
        f"across the statement date range."
    )

    # Most active spending day

    weekdays = (
        expenses.groupby(
            expenses["date"].dt.day_name()
        )["amount"]
        .sum()
    )

    if not weekdays.empty:

        highest_day = weekdays.idxmax()

        insights.append(
            f"{highest_day} has the highest "
            f"total spending in your statement."
        )

    # Small payments

    small = expenses[
        expenses["amount"] <= 200
    ]

    if not small.empty:

        small_total = small["amount"].sum()

        insights.append(
            f"{len(small)} payments of ₹200 "
            f"or less add up to "
            f"₹{small_total:,.2f}."
        )

    # Unusual transactions

    if "is_anomaly" in expenses.columns:

        unusual = expenses[
            expenses["is_anomaly"]
        ]

        if not unusual.empty:

            insights.append(
                f"{len(unusual)} unusual debit "
                f"transactions were identified, "
                f"totaling "
                f"₹{unusual['amount'].sum():,.2f}."
            )

    return insights


# =====================================
# EXPENSE FORECASTING
# =====================================

def forecast_expenses(df):

    if df.empty:
        return None

    today = pd.Timestamp.today().normalize()

    first_date = df["date"].min().normalize()

    last_date = df["date"].max().normalize()

    expenses = df[
        df["type"] == "debit"
    ].copy()

    monthly = (
        expenses.groupby(
            expenses["date"].dt.to_period("M")
        )["amount"]
        .sum()
    )

    months = pd.period_range(
        first_date.to_period("M"),
        last_date.to_period("M"),
        freq="M"
    )

    complete_months = []

    for month in months:

        start = month.start_time.normalize()

        end = month.end_time.normalize()

        if (
            start >= first_date
            and end <= last_date
            and month < today.to_period("M")
        ):

            complete_months.append(month)

    if len(complete_months) < 3:
        return None

    history = monthly.reindex(
        complete_months,
        fill_value=0
    ).tail(3)

    prediction = history.mean()

    forecast_month = (
        history.index[-1] + 1
    )

    return {
        "forecast_month": str(forecast_month),
        "predicted_amount": round(
            prediction, 2
        ),
        "historical_average": round(
            history.mean(), 2
        ),
        "history": history,
        "method": "3-month moving average"
    }
