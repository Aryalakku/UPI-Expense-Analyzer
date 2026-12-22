
import pandas as pd
import re


def normalize_name(value):
    return re.sub(
        r"[^a-z0-9]",
        "",
        str(value).lower()
    )


def parse_amount(value):

    if pd.isna(value):
        return 0.0

    value = str(value).strip()

    value = value.replace(",", "")
    value = value.replace("₹", "")
    value = value.replace("INR", "")
    value = value.strip()

    if value in ["", "-", "--"]:
        return 0.0

    return pd.to_numeric(value, errors="coerce")


def parse_bank_statement(uploaded_file):

    file_name = uploaded_file.name.lower()

    uploaded_file.seek(0)

    # Read without assuming the first row is the header
    if file_name.endswith(".xls"):

        raw = pd.read_excel(
            uploaded_file,
            header=None,
            engine="xlrd"
        )

    elif file_name.endswith(".xlsx"):

        raw = pd.read_excel(
            uploaded_file,
            header=None,
            engine="openpyxl"
        )

    elif file_name.endswith(".csv"):

        raw = pd.read_csv(
            uploaded_file,
            header=None
        )

    else:

        raise ValueError("Unsupported file format")

    aliases = {

        "date": [
            "date", "transactiondate",
            "txndate", "postingdate"
        ],

        "description": [
            "description", "narration",
            "particulars", "remarks",
            "transactiondetails"
        ],

        "debit": [
            "withdrawalamt", "withdrawalamount",
            "withdrawal", "debit",
            "debitamount", "dramount"
        ],

        "credit": [
            "depositamt", "depositamount",
            "deposit", "credit",
            "creditamount", "cramount"
        ],

        "amount": [
            "amount", "transactionamount"
        ],

        "type": [
            "type", "transactiontype",
            "drcr", "creditdebit"
        ]
    }

    header_index = None
    column_map = {}

    # Automatically find the transaction header
    for index, row in raw.iterrows():

        detected = {}

        for position, value in enumerate(row):

            name = normalize_name(value)

            for field, names in aliases.items():

                if name in names:
                    detected.setdefault(field, position)

        has_basic = (
            "date" in detected
            and "description" in detected
        )

        has_amount_type = (
            "amount" in detected
            and "type" in detected
        )

        has_debit_credit = (
            "debit" in detected
            and "credit" in detected
        )

        if has_basic and (
            has_amount_type or has_debit_credit
        ):

            header_index = index
            column_map = detected
            break

    if header_index is None:

        raise ValueError(
            "Transaction table not found. "
            "Please check the statement format."
        )

    transactions = []
    skipped = 0

    # Read rows below the detected header
    for _, row in raw.iloc[header_index + 1:].iterrows():

        date_value = row.iloc[column_map["date"]]

        date = pd.to_datetime(
            date_value,
            dayfirst=True,
            errors="coerce",
            format="mixed"
        )

        # Ignore empty rows and statement footers
        if pd.isna(date):
            continue

        description = row.iloc[
            column_map["description"]
        ]

        if pd.isna(description):
            description = "Unknown"

        description = str(description).strip()

        # Standard CSV format
        if (
            "amount" in column_map
            and "type" in column_map
        ):

            amount = parse_amount(
                row.iloc[column_map["amount"]]
            )

            txn_type = str(
                row.iloc[column_map["type"]]
            ).strip().lower()

            txn_type = {
                "dr": "debit",
                "cr": "credit"
            }.get(txn_type, txn_type)

            if (
                pd.notna(amount)
                and amount != 0
                and txn_type in ["debit", "credit"]
            ):

                transactions.append([
                    date,
                    description,
                    abs(amount),
                    txn_type
                ])

            else:
                skipped += 1

        # HDFC and similar bank formats
        else:

            debit = parse_amount(
                row.iloc[column_map["debit"]]
            )

            credit = parse_amount(
                row.iloc[column_map["credit"]]
            )

            if pd.isna(debit) or pd.isna(credit):
                skipped += 1
                continue

            if debit > 0 and credit == 0:

                transactions.append([
                    date,
                    description,
                    debit,
                    "debit"
                ])

            elif credit > 0 and debit == 0:

                transactions.append([
                    date,
                    description,
                    credit,
                    "credit"
                ])

            else:
                skipped += 1

    result = pd.DataFrame(
        transactions,
        columns=[
            "Date",
            "Description",
            "Amount",
            "Type"
        ]
    )

    if result.empty:

        raise ValueError(
            "No valid transactions found "
            "in the uploaded statement."
        )

    result.attrs["skipped_rows"] = skipped

    return result
