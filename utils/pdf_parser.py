
import pdfplumber
import pandas as pd
import re


def normalize_header(value):

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(value or "").lower()
    )


def parse_amount(value):

    text = str(value or "").strip()

    text = text.replace(",", "")
    text = text.replace("₹", "")
    text = text.replace("INR", "")

    if text in ["", "-", "--", "None"]:
        return 0.0

    return float(text)


def parse_pdf_statement(uploaded_file):

    transactions = []
    skipped = 0

    uploaded_file.seek(0)

    with pdfplumber.open(uploaded_file) as pdf:

        for page in pdf.pages:

            tables = page.extract_tables()

            for table in tables:

                mapping = None

                for row in table:

                    if not row:
                        continue

                    headers = [
                        normalize_header(cell)
                        for cell in row
                    ]

                    aliases = {
                        "date": [
                            "date",
                            "transactiondate",
                            "txndate"
                        ],

                        "description": [
                            "narration",
                            "description",
                            "particulars",
                            "transactiondetails"
                        ],

                        "debit": [
                            "withdrawalamt",
                            "withdrawalamount",
                            "withdrawal",
                            "debit",
                            "debitamount"
                        ],

                        "credit": [
                            "depositamt",
                            "depositamount",
                            "deposit",
                            "credit",
                            "creditamount"
                        ]
                    }

                    detected = {}

                    for field, names in aliases.items():

                        for index, header in enumerate(headers):

                            if header in names:

                                detected[field] = index

                                break

                    if len(detected) == 4:

                        mapping = detected

                        continue

                    if mapping is None:
                        continue

                    try:

                        date = pd.to_datetime(
                            row[mapping["date"]],
                            dayfirst=True,
                            errors="coerce",
                            format="mixed"
                        )

                        if pd.isna(date):
                            continue

                        description = str(
                            row[mapping["description"]] or ""
                        ).replace("\n", " ").strip()

                        debit = parse_amount(
                            row[mapping["debit"]]
                        )

                        credit = parse_amount(
                            row[mapping["credit"]]
                        )

                        if debit > 0 and credit == 0:

                            amount = debit
                            transaction_type = "debit"

                        elif credit > 0 and debit == 0:

                            amount = credit
                            transaction_type = "credit"

                        else:

                            skipped += 1
                            continue

                        transactions.append({
                            "Date": date,
                            "Description": description,
                            "Amount": amount,
                            "Type": transaction_type
                        })

                    except (
                        ValueError,
                        TypeError,
                        IndexError
                    ):

                        skipped += 1

    if not transactions:

        raise ValueError(
            "No supported transaction tables found. "
            "Try uploading a CSV or Excel statement."
        )

    df = pd.DataFrame(transactions)

    df.attrs["skipped_rows"] = skipped

    return df
