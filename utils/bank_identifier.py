
import pdfplumber


BANKS = {
    "HDFC Bank": [
        "hdfc bank", "hdfc bank ltd"
    ],

    "State Bank of India": [
        "state bank of india"
    ],

    "ICICI Bank": [
        "icici bank"
    ],

    "Axis Bank": [
        "axis bank"
    ],

    "Kotak Mahindra Bank": [
        "kotak mahindra"
    ],

    "Union Bank of India": [
        "union bank of india"
    ],

    "Canara Bank": [
        "canara bank"
    ],

    "Bank of Baroda": [
        "bank of baroda"
    ],

    "Punjab National Bank": [
        "punjab national bank"
    ],

    "IDFC FIRST Bank": [
        "idfc first bank"
    ]
}


def identify_bank(uploaded_file):

    uploaded_file.seek(0)

    try:

        with pdfplumber.open(uploaded_file) as pdf:

            if not pdf.pages:
                return "Unknown Bank"

            text = (
                pdf.pages[0].extract_text() or ""
            ).lower()

            # Focus on the statement heading
            text = text[:1500]

            for bank, keywords in BANKS.items():

                if any(
                    keyword in text
                    for keyword in keywords
                ):

                    return bank

        return "Unknown Bank"

    finally:

        uploaded_file.seek(0)
