
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

from utils.preprocessing import clean_data
from utils.categorization import add_categories
from utils.anomaly_detection import detect_anomalies
from utils.bank_parser import parse_bank_statement
from utils.merchant_parser import add_merchants
from utils.bank_identifier import identify_bank
from utils.report_generator import (
    generate_excel_report,
    generate_pdf_report
)
from utils.pdf_parser import parse_pdf_statement
from utils.recurring_payments import detect_recurring_payments
from utils.advanced_analytics import (
    get_spending_heatmap,
    get_monthly_summary,
    compare_monthly_spending,
    generate_insights,
    forecast_expenses
)


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="UPI Expense Analyzer",
    page_icon="💳",
    layout="wide"
)
# Load custom CSS
css_path = (
    Path(__file__).parent
    / "assets"
    / "style.css"
)

if css_path.exists():

    st.markdown(
        f"<style>{css_path.read_text()}</style>",
        unsafe_allow_html=True
    )

st.title("UPI Analytics")

st.caption(
    "PERSONAL FINANCE INTELLIGENCE | "
    "Track • Analyze • Understand"
)


# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("Expense Analyzer")

st.sidebar.header("Upload Statement")

uploaded_file = st.sidebar.file_uploader(
    "Upload Bank or UPI Statement",
    type=["csv", "xlsx", "xls", "pdf"]
)

st.sidebar.caption(
    "Supports CSV, Excel, PDF and "
    "compatible HDFC bank statements."
)

st.sidebar.warning(
    "Use fictional data for public demonstrations."
)


# =====================================
# LOAD AND PROCESS DATA
# =====================================

try:

    if uploaded_file is not None:

        if uploaded_file.name.lower().endswith(".pdf"):
            bank_name = identify_bank(uploaded_file)
            st.sidebar.info(f"Detected Bank: {bank_name}")
            uploaded_file.seek(0)
            raw_df = parse_pdf_statement(uploaded_file)
        else:
            raw_df = parse_bank_statement(uploaded_file)

        skipped = raw_df.attrs.get("skipped_rows", 0)

        if skipped:
            st.warning(
                f"{skipped} transaction rows were skipped."
            )

    else:

        sample_path = (
            Path(__file__).parent
            / "data"
            / "sample_transactions.csv"
        )

        raw_df = pd.read_csv(sample_path)

        st.info(
            "Currently displaying fictional sample data."
        )

    # Create the dataframe
    df = clean_data(raw_df)
    df = add_merchants(df)

    # Categorize transactions
    df = add_categories(df)

    # Apply manually corrected categories

    df = df.reset_index(drop=True)

    df["transaction_id"] = (
        df["date"].astype(str)
        + "|"
        + df["description"].astype(str)
        + "|"
        + df["amount"].astype(str)
        + "|"
        + df["type"].astype(str)
    )

    df["transaction_id"] += (
        "|" + df.groupby("transaction_id")
        .cumcount().astype(str)
    )

    if "category_overrides" not in st.session_state:
        st.session_state.category_overrides = {}

    df["category"] = (
        df["transaction_id"]
        .map(st.session_state.category_overrides)
        .fillna(df["category"])
    )

    # Detect unusual payments
    df, threshold = detect_anomalies(df)

    if uploaded_file is not None and not df.empty:

        st.success(
            f"Statement processed successfully! "
            f"{len(df)} transactions imported."
        )

except Exception as e:

    st.error(f"Error processing statement: {e}")

    st.stop()


if df.empty:

    st.warning("No valid transactions found.")

    st.stop()



# =====================================
# FILTERS
# =====================================

st.sidebar.header("Filters")

today = pd.Timestamp.today().normalize()

min_date = min(
    df["date"].min().date(),
    today.date()
)

max_date = max(
    df["date"].max().date(),
    today.date()
)

period = st.sidebar.selectbox(
    "Select time period",
    [
        "All transactions",
        "Today",
        "Last 7 days",
        "Last 30 days",
        "This month",
        "Last month",
        "This year",
        "Custom range"
    ]
)

end_date = today.date()

if period == "Today":

    start_date = today.date()

elif period == "Last 7 days":

    start_date = (
        today - pd.Timedelta(days=6)
    ).date()

elif period == "Last 30 days":

    start_date = (
        today - pd.Timedelta(days=29)
    ).date()

elif period == "This month":

    start_date = today.replace(day=1).date()

elif period == "Last month":

    first_day = today.replace(day=1)

    last_month_end = (
        first_day - pd.Timedelta(days=1)
    )

    start_date = (
        last_month_end.replace(day=1).date()
    )

    end_date = last_month_end.date()

elif period == "This year":

    start_date = today.replace(
        month=1, day=1
    ).date()

elif period == "Custom range":

    date_range = st.sidebar.date_input(
        "Select date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if len(date_range) != 2:

        st.info("Select both dates.")
        st.stop()

    start_date, end_date = date_range

else:

    start_date = min_date
    end_date = max_date


st.sidebar.caption(
    f"From: {start_date:%d %b %Y}"
)

st.sidebar.caption(
    f"To: {end_date:%d %b %Y}"
)


categories = sorted(
    df["category"].unique().tolist()
)

selected_categories = st.sidebar.multiselect(
    "Expense categories",
    options=categories,
    default=categories
)

filtered_df = df[
    (df["date"].dt.date >= start_date)
    & (df["date"].dt.date <= end_date)
    & (df["category"].isin(selected_categories))
].copy()

if filtered_df.empty:

    st.warning(
        "No transactions found for this period. "
        "Try selecting another date range."
    )


# =====================================
# FINANCIAL CALCULATIONS
# =====================================

income = filtered_df[
    filtered_df["type"] == "credit"
]

expenses = filtered_df[
    filtered_df["type"] == "debit"
]

anomalies = filtered_df[
    filtered_df["is_anomaly"]
]

total_income = income["amount"].sum()

total_expenses = expenses["amount"].sum()

savings = total_income - total_expenses

savings_rate = (
    savings / total_income * 100
    if total_income > 0
    else None
)


# =====================================
# DASHBOARD METRICS
# =====================================

st.subheader("Financial Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Credits",
    f"₹{total_income:,.2f}"
)

col2.metric(
    "Total Debits",
    f"₹{total_expenses:,.2f}"
)

col3.metric(
    "Net Cash Flow",
    f"₹{savings:,.2f}"
)

col4.metric(
    "Unusual Payments",
    len(anomalies)
)

col5, col6, col7 = st.columns(3)

col5.metric(
    "Total Transactions",
    len(filtered_df)
)

col6.metric(
    "Net Cash Flow Rate",
    f"{savings_rate:.1f}%"
    if savings_rate is not None
    else "N/A"
)

col7.metric(
    "Average Expense",
    f"₹{expenses['amount'].mean():,.2f}"
    if not expenses.empty
    else "₹0.00"
)

st.caption(
    "Metrics reflect the selected transactions. "
    "Credits and debits may include transfers."
)

st.divider()


# =====================================
# DASHBOARD TABS
# =====================================

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs([
    "📊 Overview",
    "📈 Spending Trends",
    "⚠️ Unusual Payments",
    "📋 Transactions",
    "💰 Budget Tracker",
    "🔄 Recurring Payments",
    "🧠 Smart Insights",
    "🔮 Forecast",
    "📑 Reports"
])


# =====================================
# TAB 1: OVERVIEW
# =====================================

with tab1:

    if not expenses.empty:

        category_summary = (
            expenses.groupby("category")["amount"]
            .sum()
            .reset_index()
            .sort_values("amount", ascending=False)
        )

        left, right = st.columns(2)

        with left:

            st.subheader("Spending by Category")

            fig = px.pie(
                category_summary,
                names="category",
                values="amount",
                hole=0.5
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            st.subheader("Category Comparison")

            fig = px.bar(
                category_summary,
                x="category",
                y="amount",
                color="category",
                labels={
                    "category": "Category",
                    "amount": "Amount (₹)"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.subheader("Top 10 Payment Descriptions")

        merchants = (
            expenses.groupby("description")["amount"]
            .sum()
            .nlargest(10)
            .reset_index()
            .sort_values("amount")
        )

        fig = px.bar(
            merchants,
            x="amount",
            y="description",
            orientation="h",
            color="amount",
            labels={
                "amount": "Total Spending (₹)",
                "description": "Merchant"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Automatic Spending Insights")

        top_category = category_summary.iloc[0]

        percentage = (
            top_category["amount"] / total_expenses
        ) * 100

        st.info(
            f"Your highest spending category is "
            f"{top_category['category']}, accounting "
            f"for {percentage:.1f}% of total expenses."
        )

        st.write(
            f"Highest single expense: "
            f"₹{expenses['amount'].max():,.2f}"
        )

    else:

        st.info("No expenses in this selection.")


# =====================================
# TAB 2: SPENDING TRENDS
# =====================================

with tab2:

    if filtered_df.empty:
        st.info("No transactions for this period.")
    else:
        st.subheader("Monthly Credits vs Debits")

        monthly = (
            filtered_df.groupby(["month", "type"])["amount"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            monthly,
            x="month",
            y="amount",
            color="type",
            barmode="group",
            color_discrete_map={
                "credit": "#22c55e",
                "debit": "#ef4444"
            },
            labels={
                "month": "Month",
                "amount": "Amount (₹)",
                "type": "Transaction Type"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        if not expenses.empty:

            st.subheader("Monthly Spending Trend")

            monthly_expenses = (
                expenses.groupby("month")["amount"]
                .sum()
                .reset_index()
                .sort_values("month")
            )

            fig = px.line(
                monthly_expenses,
                x="month",
                y="amount",
                markers=True,
                labels={
                    "month": "Month",
                    "amount": "Expenses (₹)"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.subheader("Daily Spending Trend")

            daily = (
                expenses.groupby(
                    expenses["date"].dt.normalize()
                )["amount"]
                .sum()
                .reset_index()
            )

            fig = px.area(
                daily,
                x="date",
                y="amount",
                labels={
                    "date": "Date",
                    "amount": "Expenses (₹)"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.subheader("Spending by Day of the Week")

            day_order = [
                "Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday",
                "Sunday"
            ]

            weekly = (
                expenses.groupby("day")["amount"]
                .sum()
                .reindex(day_order, fill_value=0)
                .reset_index()
            )

            fig = px.bar(
                weekly,
                x="day",
                y="amount",
                color="amount",
                labels={
                    "day": "Day",
                    "amount": "Spending (₹)"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


# =====================================
# TAB 3: UNUSUAL PAYMENTS
# =====================================

with tab3:

    st.subheader("Unusual Payment Detection")

    if threshold is not None:

        st.metric(
            "Unusual Payment Threshold",
            f"₹{threshold:,.2f}"
        )

        st.caption(
            "Calculated using the IQR method "
            "on all loaded debit transactions."
        )

    else:

        st.info(
            "Not enough debit transactions "
            "to calculate a threshold."
        )

    if not anomalies.empty:

        st.warning(
            f"{len(anomalies)} unusual payments detected."
        )

        st.dataframe(
            anomalies[
                ["date", "description", "amount", "category"]
            ],
            use_container_width=True,
            hide_index=True
        )

    elif threshold is not None and not expenses.empty:

        st.success("No unusual payments detected.")

    if not expenses.empty:

        st.subheader("Transaction Amount Distribution")

        fig = px.scatter(
            expenses,
            x="date",
            y="amount",
            color="is_anomaly",
            hover_data=["description", "category"],
            color_discrete_map={
                True: "#ef4444",
                False: "#22c55e"
            },
            labels={
                "date": "Date",
                "amount": "Amount (₹)",
                "is_anomaly": "Unusual Payment"
            }
        )

        if threshold is not None:

            fig.add_hline(
                y=threshold,
                line_dash="dash",
                line_color="orange",
                annotation_text="IQR Threshold"
            )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.caption(
        "Unusual payments are statistical outliers, "
        "not confirmed fraudulent transactions."
    )


# =====================================
# TAB 4: TRANSACTIONS
# =====================================


with tab4:

    st.subheader("Transaction History")

    search = st.text_input(
        "Search merchant or description"
    )

    display_df = filtered_df.copy()

    if search:

        display_df = display_df[
            display_df["description"].str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
            |
            display_df["merchant"].str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        ]

    category_options = sorted(
        set(df["category"].unique()) |
        {
            "Food & Dining",
            "Groceries",
            "Shopping",
            "Transport",
            "Fuel",
            "Entertainment",
            "Mobile & Internet",
            "Healthcare",
            "Education",
            "Rent",
            "Utilities",
            "Investment",
            "Loan & EMI",
            "Insurance",
            "Personal Care",
            "Fitness",
            "Bank Charges",
            "Cash Withdrawal",
            "Transfers",
            "Salary",
            "Refund",
            "Interest",
            "Cashback",
            "Other Credits",
            "Others"
        }
    )

    st.caption(
        "Double-click a category to change it."
    )

    editor_df = display_df[[
        "transaction_id",
        "date",
        "description",
        "merchant",
        "amount",
        "type",
        "category"
    ]].copy()

    edited_df = st.data_editor(
        editor_df,

        column_config={

            "transaction_id": None,

            "category": st.column_config.SelectboxColumn(
                "Category",
                options=category_options,
                required=True
            ),

            "amount": st.column_config.NumberColumn(
                "Amount",
                format="₹%.2f"
            ),

            "date": st.column_config.DateColumn(
                "Date",
                format="DD/MM/YYYY"
            )
        },

        disabled=[
            "transaction_id",
            "date",
            "description",
            "merchant",
            "amount",
            "type"
        ],

        hide_index=True,

        use_container_width=True,

        num_rows="fixed"
    )

    c1, c2 = st.columns(2)

    if c1.button("Save Category Changes"):

        for _, row in edited_df.iterrows():

            st.session_state.category_overrides[
                row["transaction_id"]
            ] = row["category"]

        st.rerun()

    if c2.button("Reset Category Changes"):

        st.session_state.category_overrides = {}

        st.rerun()

    csv = edited_df.drop(
        columns=["transaction_id"]
    ).to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Analyzed CSV",
        data=csv,
        file_name="analyzed_transactions.csv",
        mime="text/csv"
    )



# =====================================
# TAB 5: BUDGET TRACKER
# =====================================

with tab5:
    st.subheader("Monthly Budget Tracker")
    current_month = pd.Timestamp.today().strftime("%Y-%m")
    available_months = sorted(
        set(df["month"].unique()) | {current_month}, reverse=True
    )
    budget_month = st.selectbox(
        "Select budget month", available_months,
        index=available_months.index(current_month)
    )
    monthly_budget = st.number_input(
        "Set monthly budget (₹)", min_value=100,
        max_value=10000000, value=30000, step=500,
        key=f"budget_{budget_month}"
    )
    month_expenses = df[
        (df["month"] == budget_month) & (df["type"] == "debit")
    ]
    amount_spent = month_expenses["amount"].sum()
    remaining = monthly_budget - amount_spent
    usage = float(amount_spent / monthly_budget)
    b1, b2, b3 = st.columns(3)
    b1.metric("Monthly Budget", f"₹{monthly_budget:,.2f}")
    b2.metric("Recorded Debits", f"₹{amount_spent:,.2f}")
    b3.metric("Remaining Budget", f"₹{remaining:,.2f}")
    st.progress(max(0.0, min(usage, 1.0)))
    st.write(f"Budget utilization: {usage:.1%}")
    if month_expenses.empty:
        st.info("No debit transactions available for this month.")
    elif usage > 1:
        st.error("Monthly budget exceeded.")
    elif usage == 1:
        st.warning("Monthly budget fully used.")
    elif usage >= 0.8:
        st.warning("Approaching your monthly budget limit.")
    else:
        st.success("Recorded debits are within your budget.")
    if not month_expenses.empty:
        summary = month_expenses.groupby("category")["amount"].sum().reset_index()
        fig = px.bar(summary, x="amount", y="category", orientation="h",
                     color="category", title="Monthly Spending Breakdown",
                     labels={"amount": "Amount (₹)", "category": "Category"})
        st.plotly_chart(fig, use_container_width=True)
    st.caption("Uses all loaded debits for the selected month, including transfers. "
               "Statement coverage may be incomplete. Budgets are not saved permanently.")


# =====================================
# TAB 6: RECURRING PAYMENTS
# =====================================

with tab6:

    st.subheader("Recurring Payment Detection")

    recurring = detect_recurring_payments(df)

    if recurring.empty:

        st.info(
            "No recurring payment patterns "
            "were identified."
        )

        st.caption(
            "At least three similar payments "
            "are required for detection."
        )

    else:

        monthly_cost = 0

        for _, payment in recurring.iterrows():

            amount = payment["average_amount"]

            if payment["frequency"] == "Monthly":

                monthly_cost += amount

            elif payment["frequency"] == "Weekly":

                monthly_cost += amount * 52 / 12

            elif payment["frequency"] == "Fortnightly":

                monthly_cost += amount * 26 / 12

        annual_cost = monthly_cost * 12

        r1, r2, r3 = st.columns(3)

        r1.metric(
            "Recurring Patterns",
            len(recurring)
        )

        r2.metric(
            "Estimated Monthly Cost",
            f"₹{monthly_cost:,.2f}"
        )

        r3.metric(
            "Estimated Annual Cost",
            f"₹{annual_cost:,.2f}"
        )

        st.divider()

        st.subheader("Detected Payment Patterns")

        st.dataframe(
            recurring,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Recurring Payment Breakdown")

        fig = px.bar(
            recurring,
            x="merchant",
            y="average_amount",
            color="frequency",
            labels={
                "merchant": "Merchant",
                "average_amount": "Average Payment (₹)",
                "frequency": "Frequency"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Estimated Upcoming Payments")

        upcoming = recurring.sort_values(
            "estimated_next_payment"
        )

        st.dataframe(
            upcoming[[
                "merchant",
                "average_amount",
                "frequency",
                "estimated_next_payment"
            ]],
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "Detected patterns are estimates based "
        "on all loaded transactions, not confirmed "
        "subscriptions or scheduled payments."
    )

# =====================================
# TAB 7: SMART INSIGHTS
# =====================================

with tab7:

    st.subheader("Intelligent Spending Insights")

    st.caption(
        "Automatically generated from your "
        "selected transactions."
    )

    insights = generate_insights(filtered_df)

    for insight in insights:

        st.info(insight)

    st.divider()

    # Monthly comparison

    st.subheader("Month-over-Month Comparison")

    comparison = compare_monthly_spending(df)

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "This Month",
        f"₹{comparison['current_month']:,.2f}"
    )

    m2.metric(
        "Last Month — Same Period",
        f"₹{comparison['previous_month']:,.2f}"
    )

    percentage = comparison["percentage"]

    m3.metric(
        "Spending Change",
        f"{percentage:+.1f}%"
        if percentage is not None
        else "N/A"
    )

    st.caption(
        "Compares equivalent month-to-date "
        "periods using all loaded transactions. "
        "Missing statement dates can affect results."
    )

    if percentage is not None:

        if percentage > 0:

            st.warning(
                f"Your recorded debits increased "
                f"by {percentage:.1f}%."
            )

        elif percentage < 0:

            st.success(
                f"Your recorded debits decreased "
                f"by {abs(percentage):.1f}%."
            )

        else:

            st.info(
                "Your recorded spending is unchanged."
            )

    st.divider()

    
    # =====================================
    # SPENDING CALENDAR HEATMAP
    # =====================================

    st.subheader("Spending Calendar Heatmap")

    heatmap = get_spending_heatmap(filtered_df)

    if not heatmap.empty:

        # Limit the color scale to reduce
        # the visual impact of large payments

        values = heatmap.stack()
        positive = values[values > 0]

        color_max = (
            float(positive.quantile(0.90))
            if not positive.empty
            else 1
        )

        # Actual date for every calendar cell

        custom_dates = [
            [
                (
                    pd.Timestamp(week)
                    + pd.Timedelta(days=i)
                ).strftime("%d %b %Y")

                for week in heatmap.columns
            ]

            for i in range(len(heatmap.index))
        ]

        fig = go.Figure(
            data=go.Heatmap(

                z=heatmap.values,

                x=[
                    week.strftime("%d %b %Y")
                    for week in heatmap.columns
                ],

                y=[
                    day[:3]
                    for day in heatmap.index
                ],

                customdata=custom_dates,

                colorscale=[
                    [0.00, "#21262D"],
                    [0.01, "#0E4429"],
                    [0.25, "#006D32"],
                    [0.50, "#26A641"],
                    [1.00, "#39D353"]
                ],

                zmin=0,

                zmax=color_max,

                xgap=4,

                ygap=4,

                hoverongaps=False,

                hovertemplate=(
                    "Date: %{customdata}<br>"
                    "Spending: ₹%{z:,.2f}"
                    "<extra></extra>"
                ),

                colorbar=dict(
                    title="Amount (₹)",
                    thickness=12,
                    len=0.85
                )
            )
        )

        fig.update_layout(

            template="plotly_dark",

            height=300,

            paper_bgcolor="rgba(0,0,0,0)",

            plot_bgcolor="rgba(0,0,0,0)",

            margin=dict(
                l=10,
                r=10,
                t=35,
                b=10
            ),

            xaxis=dict(
                type="category",
                side="top",
                showgrid=False,
                tickangle=0,
                nticks=8,
                title=None
            ),

            yaxis=dict(
                autorange="reversed",
                showgrid=False,
                title=None
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Each square represents one day. "
            "Brighter green indicates higher spending. "
            "Hover over a square to view its date "
            "and actual transaction total."
        )

    else:

        st.info(
            "No spending data available."
        )


# =====================================
# TAB 8: EXPENSE FORECAST
# =====================================

with tab8:

    st.subheader("Expense Forecasting")

    st.caption(
        "Historical spending analysis using "
        "a three-month moving average."
    )

    forecast = forecast_expenses(df)

    if forecast is None:

        st.warning(
            "At least three complete historical "
            "months are required for forecasting."
        )

    else:

        predicted = forecast["predicted_amount"]

        forecast_month = forecast["forecast_month"]

        f1, f2 = st.columns(2)

        f1.metric(
            f"Estimated Spending — {forecast_month}",
            f"₹{predicted:,.2f}"
        )

        f2.metric(
            "Historical Monthly Average",
            f"₹{forecast['historical_average']:,.2f}"
        )

        st.divider()

        history = forecast["history"]

        chart_data = pd.DataFrame({
            "month": history.index.astype(str),
            "amount": history.values,
            "status": "Actual"
        })

        forecast_row = pd.DataFrame({
            "month": [forecast_month],
            "amount": [predicted],
            "status": ["Forecast"]
        })

        chart_data = pd.concat(
            [chart_data, forecast_row],
            ignore_index=True
        )

        fig = px.bar(
            chart_data,
            x="month",
            y="amount",
            color="status",
            color_discrete_map={
                "Actual": "#818CF8",
                "Forecast": "#2DD4BF"
            },
            labels={
                "month": "Month",
                "amount": "Spending (₹)",
                "status": "Data Type"
            },
            title="Historical Spending vs Forecast"
        )

        fig.update_layout(
            template="plotly_dark",
            height=450
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Forecast Summary")

        st.info(
            f"Based on your last three complete "
            f"historical months, estimated spending "
            f"for {forecast_month} is "
            f"₹{predicted:,.2f}."
        )

        st.caption(
            "This is a statistical estimate, "
            "not a guaranteed future expense. "
            "Incomplete statements, transfers "
            "and unusual payments affect accuracy."
        )


# =====================================
# TAB 9: FINANCIAL REPORTS
# =====================================

with tab9:

    st.subheader("Financial Reports")

    st.caption(
        "Generate and download your personal "
        "financial analysis."
    )

    report_scope = st.radio(
        "Report period",
        [
            "Selected Transactions",
            "All Transactions"
        ]
    )

    report_df = (
        filtered_df
        if report_scope == "Selected Transactions"
        else df
    )

    if not report_df.empty:

        report_credits = report_df[
            report_df["type"] == "credit"
        ]["amount"].sum()

        report_debits = report_df[
            report_df["type"] == "debit"
        ]["amount"].sum()

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Transactions",
            len(report_df)
        )

        c2.metric(
            "Total Credits",
            f"₹{report_credits:,.2f}"
        )

        c3.metric(
            "Total Debits",
            f"₹{report_debits:,.2f}"
        )

        st.divider()

        left, right = st.columns(2)

        with left:

            st.subheader("📊 Excel Report")

            st.write(
                "Detailed financial workbook "
                "with five analytical worksheets."
            )

            excel_data = generate_excel_report(
                report_df
            )

            st.download_button(

                label="Download Excel Report",

                data=excel_data,

                file_name="UPI_Financial_Report.xlsx",

                mime=(
                    "application/vnd.openxmlformats-"
                    "officedocument.spreadsheetml.sheet"
                ),

                use_container_width=True
            )

        with right:

            st.subheader("📄 PDF Report")

            st.write(
                "Professional financial summary "
                "with spending analysis."
            )

            pdf_data = generate_pdf_report(
                report_df
            )

            st.download_button(

                label="Download PDF Report",

                data=pdf_data,

                file_name="UPI_Financial_Report.pdf",

                mime="application/pdf",

                use_container_width=True
            )

        st.divider()

        st.caption(
            "Reports contain private financial information. "
            "Share them only with trusted recipients."
        )

    else:

        st.warning(
            "No transactions available for export."
        )


# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "UPI Expense Analyzer | "
    "Python Data Analytics Project"
)
