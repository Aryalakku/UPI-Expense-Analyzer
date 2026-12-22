
import pandas as pd

from io import BytesIO

from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment
)

from openpyxl.utils import get_column_letter


def generate_excel_report(df):

    output = BytesIO()

    credits = df[df["type"] == "credit"]

    debits = df[df["type"] == "debit"]

    total_credits = credits["amount"].sum()

    total_debits = debits["amount"].sum()

    summary = pd.DataFrame({
        "Metric": [
            "Total Credits",
            "Total Debits",
            "Net Cash Flow",
            "Total Transactions",
            "Average Debit"
        ],

        "Value": [
            total_credits,
            total_debits,
            total_credits - total_debits,
            len(df),
            debits["amount"].mean()
            if not debits.empty else 0
        ]
    })

    categories = (
        debits.groupby("category")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    monthly = (
        df.groupby(["month", "type"])["amount"]
        .sum()
        .reset_index()
    )

    unusual = df[
        df["is_anomaly"]
    ].copy()

    transactions = df.drop(
        columns=["transaction_id"],
        errors="ignore"
    ).copy()

    unusual = unusual.drop(
        columns=["transaction_id"],
        errors="ignore"
    )

    # Prevent untrusted transaction descriptions
    # from becoming Excel formulas.

    def safe_excel_value(value):

        if isinstance(value, str):

            if value.lstrip().startswith(
                ("=", "+", "-", "@")
            ):

                return "'" + value

        return value

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        sheets = {
            "Financial Summary": summary,
            "All Transactions": transactions,
            "Category Breakdown": categories,
            "Monthly Analysis": monthly,
            "Unusual Payments": unusual
        }

        for name, data in sheets.items():

            data = data.copy()

            for column in data.select_dtypes(
                include=["object", "string"]
            ).columns:

                data[column] = data[column].map(
                    safe_excel_value
                )

            data.to_excel(
                writer,
                sheet_name=name,
                index=False
            )

        for sheet in writer.book.worksheets:

            sheet.freeze_panes = "A2"

            sheet.auto_filter.ref = sheet.dimensions

            for cell in sheet[1]:

                cell.fill = PatternFill(
                    fill_type="solid",
                    fgColor="172554"
                )

                cell.font = Font(
                    color="FFFFFF",
                    bold=True
                )

                cell.alignment = Alignment(
                    horizontal="center"
                )

            for column in sheet.columns:

                max_length = max(
                    len(str(cell.value or ""))
                    for cell in column
                )

                letter = get_column_letter(
                    column[0].column
                )

                sheet.column_dimensions[
                    letter
                ].width = min(
                    max(max_length + 3, 15),
                    65
                )

    output.seek(0)

    return output.getvalue()

from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_pdf_report(df):

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    elements = []

    navy = colors.HexColor("#172554")
    light_blue = colors.HexColor("#EFF6FF")

    def money(amount):

        return f"INR {amount:,.2f}"

    def create_table(data, widths):

        table = Table(
            data,
            colWidths=widths,
            repeatRows=1
        )

        table.setStyle(TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0), navy),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),

            ("FONTSIZE", (0, 0), (-1, -1), 10),

            ("ALIGN", (0, 0), (-1, -1), "LEFT"),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),

            ("TOPPADDING", (0, 0), (-1, -1), 9),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, light_blue]),

            ("GRID", (0, 0), (-1, -1),
             0.3, colors.HexColor("#CBD5E1"))

        ]))

        return table

    credits = df[df["type"] == "credit"]

    debits = df[df["type"] == "debit"]

    total_credits = credits["amount"].sum()

    total_debits = debits["amount"].sum()

    net_cash_flow = total_credits - total_debits

    anomalies = df[df["is_anomaly"]]

    # REPORT HEADER

    elements.append(
        Paragraph("UPI ANALYTICS", styles["Title"])
    )

    elements.append(
        Paragraph(
            "Personal Finance Intelligence Report",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            f"Generated: {datetime.now():%d %B %Y}",
            styles["Normal"]
        )
    )

    if not df.empty:

        elements.append(
            Paragraph(
                f"Transaction period: "
                f"{df['date'].min():%d %b %Y} - "
                f"{df['date'].max():%d %b %Y}",
                styles["Normal"]
            )
        )

    elements.append(Spacer(1, 20))

    # FINANCIAL SUMMARY

    elements.append(
        Paragraph("1. Financial Summary", styles["Heading2"])
    )

    summary = [

        ["Metric", "Value"],

        ["Total Credits", money(total_credits)],

        ["Total Debits", money(total_debits)],

        ["Net Cash Flow", money(net_cash_flow)],

        ["Total Transactions", str(len(df))],

        ["Average Debit",
         money(debits["amount"].mean())
         if not debits.empty else money(0)],

        ["Unusual Payments", str(len(anomalies))]
    ]

    elements.append(
        create_table(summary, [290, 230])
    )

    elements.append(Spacer(1, 20))

    # CATEGORY BREAKDOWN

    elements.append(
        Paragraph(
            "2. Category-wise Spending",
            styles["Heading2"]
        )
    )

    category_summary = (
        debits.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    category_data = [
        ["Category", "Amount", "Share"]
    ]

    for category, amount in category_summary.items():

        percentage = (
            amount / total_debits * 100
            if total_debits > 0 else 0
        )

        category_data.append([

            Paragraph(
                escape(str(category)),
                styles["Normal"]
            ),

            money(amount),

            f"{percentage:.1f}%"
        ])

    if len(category_data) == 1:

        category_data.append(
            ["No debit transactions", "-", "-"]
        )

    elements.append(
        create_table(category_data, [240, 180, 100])
    )

    elements.append(Spacer(1, 20))

    # MONTHLY ANALYSIS

    elements.append(
        Paragraph("3. Monthly Analysis", styles["Heading2"])
    )

    monthly = (
        df.groupby(["month", "type"])["amount"]
        .sum()
        .unstack(fill_value=0)
        .reindex(columns=["credit", "debit"], fill_value=0)
        .sort_index()
    )

    monthly_data = [
        ["Month", "Credits", "Debits", "Net Cash Flow"]
    ]

    for month, row in monthly.iterrows():

        credit = row["credit"]

        debit = row["debit"]

        monthly_data.append([

            str(month),

            money(credit),

            money(debit),

            money(credit - debit)
        ])

    elements.append(
        create_table(
            monthly_data,
            [85, 145, 145, 145]
        )
    )

    elements.append(Spacer(1, 20))

    # UNUSUAL PAYMENT SUMMARY

    elements.append(
        Paragraph(
            "4. Unusual Payment Summary",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            f"Detected unusual payments: {len(anomalies)}",
            styles["Normal"]
        )
    )

    elements.append(
        Paragraph(
            f"Total unusual payment amount: "
            f"{money(anomalies['amount'].sum())}",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 10))

    if not anomalies.empty:

        anomaly_data = [
            ["Date", "Merchant", "Amount"]
        ]

        top_anomalies = anomalies.sort_values(
            "amount",
            ascending=False
        ).head(10)

        for _, row in top_anomalies.iterrows():

            anomaly_data.append([

                row["date"].strftime("%d/%m/%Y"),

                Paragraph(
                    escape(str(row["merchant"])),
                    styles["Normal"]
                ),

                money(row["amount"])
            ])

        elements.append(
            create_table(
                anomaly_data,
                [100, 270, 150]
            )
        )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "Unusual payments are statistical outliers, "
            "not confirmed fraudulent transactions. "
            "Credits and debits may include transfers. "
            "Results depend on statement coverage.",
            styles["Normal"]
        )
    )

    # PAGE FOOTER

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 9)

        canvas.setFillColor(colors.grey)

        canvas.drawString(
            36, 20,
            "UPI Expense Analyzer | Financial Report"
        )

        canvas.drawRightString(
            A4[0] - 36,
            20,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        elements,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    output.seek(0)

    return output.getvalue()
