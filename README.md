
# Expense Tracker System

A desktop-based Expense Tracker application built using Python, PySide6 and SQLite.

## Features

- Dashboard with financial summary
- Add, Edit and Delete Transactions
- Income and Expense Management
- Category Management
- Monthly Budget Management
- Budget Spending Overview
- Financial Analytics
- Monthly Income and Expense Charts
- CSV Export
- PDF Financial Reports
- SQLite Database Storage
- Professional User Interface

## Technologies Used

- Python
- PySide6
- SQLite
- Matplotlib
- ReportLab

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Open the project folder:

```bash
cd expense-tracker-system
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate virtual environment on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python main.py
```

## Project Structure

```text
expense-tracker-system/
│
├── database/
│   └── db.py
│
├── ui/
│   ├── main_window.py
│   ├── dashboard.py
│   ├── transactions.py
│   ├── budgets.py
│   ├── analytics.py
│   ├── styles.py
│   └── pdf_report.py
│
├── main.py
├── requirements.txt
└── README.md
```

## Database

The application uses SQLite for storing transactions, categories and budgets.

## Author

Your Name

## License

This project is created for educational and portfolio purposes.
