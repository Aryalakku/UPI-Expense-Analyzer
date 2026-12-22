
import re

MERCHANTS = {
    "Swiggy": ["swiggy"],
    "Zomato": ["zomato"],
    "Amazon Pay": ["amazon pay", "amazonpay"],
    "Amazon": ["amazon"],
    "Flipkart": ["flipkart"],
    "Myntra": ["myntra"],
    "Uber": ["uber"],
    "Rapido": ["rapido"],
    "Ola": ["ola"],
    "DMart": ["dmart", "d mart"],
    "Blinkit": ["blinkit"],
    "Zepto": ["zepto"],
    "BigBasket": ["bigbasket"],
    "Netflix": ["netflix"],
    "Spotify": ["spotify"],
    "BookMyShow": ["bookmyshow"],
    "Jio": ["jio"],
    "Airtel": ["airtel"],
    "Apollo Pharmacy": ["apollo"],
    "Google Pay": ["google pay", "gpay"],
    "PhonePe": ["phonepe"],
    "Paytm": ["paytm"]
}


def identify_merchant(description):

    text = str(description).lower()

    for merchant, keywords in MERCHANTS.items():

        for keyword in keywords:

            pattern = (
                r"(?<![a-z])"
                + re.escape(keyword)
                + r"(?![a-z])"
            )

            if re.search(pattern, text):
                return merchant

    if "salary" in text:
        return "Salary"

    if "rent" in text:
        return "Rent"

    if "upi" in text:
        return "Unknown UPI Merchant"

    return "Unknown Merchant"


def add_merchants(df):

    df = df.copy()

    df["merchant"] = df["description"].apply(
        identify_merchant
    )

    return df
