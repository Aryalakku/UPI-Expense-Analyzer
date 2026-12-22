# 💳 UPI Expense Analyzer

### Personal Finance Intelligence Platform

Track • Analyze • Understand

UPI Expense Analyzer is a Python-based personal finance analytics application designed to transform bank statements and digital payment transactions into meaningful financial insights through an interactive dashboard.

## 🚀 Features

- CSV, Excel and compatible PDF bank statement processing
- Automatic bank identification for PDF statements
- Merchant identification
- Intelligent rule-based transaction categorization
- Manual category correction
- Interactive financial dashboard
- Advanced date range filtering
- Monthly budget tracking
- Statistical unusual payment detection
- Recurring payment identification
- Spending calendar heatmap
- Month-over-month spending comparison
- Automated financial insights
- Expense forecasting using moving averages
- Downloadable CSV, Excel and PDF reports

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Interactive web application |
| Pandas | Data processing and analytics |
| Plotly | Interactive data visualization |
| PDFPlumber | PDF statement extraction |
| OpenPyXL | Excel report generation |
| ReportLab | PDF report generation |
| XLRD | Legacy Excel support |

## ⚙️ How It Works

1. Upload a supported bank statement.
2. Extract and clean transaction data.
3. Identify merchants and transaction categories.
4. Analyze spending patterns and unusual payments.
5. Generate interactive financial visualizations.
6. Track budgets and recurring expenses.
7. Forecast future spending.
8. Download financial reports.

## 📦 Installation

Clone this repository and open the project directory.

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the environment on macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run app.py
```

## 🔒 Privacy

The repository includes fictional sample transactions for demonstration purposes. Users should avoid uploading sensitive financial statements to public demonstration deployments.

## ⚠️ Limitations

- PDF processing supports compatible text-based statement layouts.
- Scanned and password-protected PDFs may not be supported.
- Transaction categorization is rule-based.
- Expense forecasts are statistical estimates.
- Unusual transactions are not necessarily fraudulent.
- Manual category corrections are session-based.

## 🔮 Future Enhancements

- Machine learning-based transaction classification
- OCR support for scanned bank statements
- Persistent user accounts and database integration
- Personalized financial recommendations
- Multi-account financial analysis
- Mobile-friendly application

## 👨‍💻 Developer

**Arya Lakku**

Python | Data Analytics | Application Development

---

Built to make personal financial data easier to understand.