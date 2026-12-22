
import re

CATEGORY_RULES = {
    "Food & Dining": [
        "swiggy", "zomato", "restaurant",
        "cafe", "pizza", "dominos", "kfc",
        "mcdonald", "biryani", "bakery",
        "food", "tea", "coffee", "hotel"
    ],

    "Groceries": [
        "dmart", "d mart", "bigbasket",
        "blinkit", "zepto", "grocery",
        "supermarket", "reliance fresh",
        "vegetables", "kirana"
    ],

    "Shopping": [
        "amazon", "flipkart", "myntra",
        "ajio", "meesho", "shopping",
        "clothing", "fashion", "mall"
    ],

    "Transport": [
        "uber", "ola", "rapido",
        "metro", "irctc", "redbus",
        "railway", "parking", "toll"
    ],

    "Fuel": [
        "petrol", "diesel", "fuel",
        "indian oil", "iocl", "hpcl",
        "bharat petroleum"
    ],

    "Entertainment": [
        "netflix", "spotify", "hotstar",
        "bookmyshow", "cinema", "movie",
        "prime video", "youtube premium"
    ],

    "Mobile & Internet": [
        "jio", "airtel", "bsnl",
        "recharge", "broadband",
        "wifi", "internet"
    ],

    "Healthcare": [
        "apollo", "pharmacy", "hospital",
        "medical", "clinic", "medicine",
        "medplus", "diagnostic"
    ],

    "Education": [
        "college", "school", "university",
        "udemy", "coursera", "tuition",
        "exam fee", "education"
    ],

    "Rent": [
        "rent", "house rent", "room rent"
    ],

    "Utilities": [
        "electricity", "water bill",
        "gas bill", "power bill",
        "municipal"
    ],

    "Investment": [
        "zerodha", "groww", "upstox",
        "mutual fund", "sip",
        "angel one"
    ],

    "Loan & EMI": [
        "emi", "loan repayment",
        "loan payment"
    ],

    "Insurance": [
        "insurance", "lic premium",
        "policy premium"
    ],

    "Personal Care": [
        "salon", "spa", "cosmetics",
        "skincare", "nykaa"
    ],

    "Fitness": [
        "gym", "fitness", "cult fit",
        "protein", "sports"
    ],

    "Bank Charges": [
        "bank charges", "service charge",
        "annual fee", "atm charges"
    ],

    "Cash Withdrawal": [
        "atm withdrawal", "cash withdrawal"
    ],

    "Transfers": [
        "self transfer", "own account transfer",
        "fund transfer"
    ]
}


def categorize_transaction(description,
                           transaction_type,
                           merchant=""):

    text = f"{description} {merchant}".lower()

    if transaction_type == "credit":

        if "salary" in text:
            return "Salary"

        if "refund" in text:
            return "Refund"

        if "interest" in text:
            return "Interest"

        if "cashback" in text:
            return "Cashback"

        return "Other Credits"

    for category, keywords in CATEGORY_RULES.items():

        for keyword in keywords:

            pattern = (
                r"(?<![a-z])"
                + re.escape(keyword)
                + r"(?![a-z])"
            )

            if re.search(pattern, text):
                return category

    return "Others"


def add_categories(df):

    df = df.copy()

    df["category"] = df.apply(
        lambda row: categorize_transaction(
            row["description"],
            row["type"],
            row.get("merchant", "")
        ),
        axis=1
    )

    return df
