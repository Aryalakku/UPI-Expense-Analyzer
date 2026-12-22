
import pandas as pd

from utils.preprocessing import clean_data
from utils.merchant_parser import add_merchants
from utils.categorization import add_categories

from utils.advanced_analytics import (
    get_spending_heatmap,
    get_monthly_summary,
    compare_monthly_spending,
    generate_insights,
    forecast_expenses
)

df = pd.read_csv(
    "data/sample_transactions.csv"
)

df = clean_data(df)

df = add_merchants(df)

df = add_categories(df)

print("\nMONTHLY SUMMARY")
print(get_monthly_summary(df))

print("\nSPENDING HEATMAP")
print(get_spending_heatmap(df).shape)

print("\nMONTHLY COMPARISON")
print(compare_monthly_spending(df))

print("\nSMART INSIGHTS")

for insight in generate_insights(df):
    print("-", insight)

print("\nFORECAST")
print(forecast_expenses(df))

print("\nAnalytics test completed!")
