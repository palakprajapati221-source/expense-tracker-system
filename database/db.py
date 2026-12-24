
import sqlite3
import sys
import shutil
import os
from pathlib import Path
from datetime import date


class Database:

    def __init__(self, database_name="expense_tracker.db"):

        if getattr(sys, "frozen", False):
            app_folder = Path(
                os.environ.get("LOCALAPPDATA", str(Path.home()))
            ) / "ExpenseTrackerData"

            bundled_folder = Path(__file__).resolve().parent

        else:
            app_folder = Path(__file__).resolve().parent
            bundled_folder = app_folder

        app_folder.mkdir(parents=True, exist_ok=True)

        self.database_path = app_folder / database_name

        if not self.database_path.exists():
            old_database = bundled_folder / database_name

            if old_database.exists():
                shutil.copy2(old_database, self.database_path)

        self.connection = sqlite3.connect(str(self.database_path))
        self.connection.row_factory = sqlite3.Row

        self.create_tables()
        self.insert_default_categories()

    def execute(self, query, parameters=()):
        cursor = self.connection.cursor()
        cursor.execute(query, parameters)
        self.connection.commit()
        return cursor

    def fetch_all(self, query, parameters=()):
        cursor = self.connection.cursor()
        cursor.execute(query, parameters)
        return [dict(row) for row in cursor.fetchall()]

    def fetch_one(self, query, parameters=()):
        cursor = self.connection.cursor()
        cursor.execute(query, parameters)
        row = cursor.fetchone()
        return dict(row) if row else None

    def create_tables(self):

        self.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                kind TEXT NOT NULL
            )
        """)

        self.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                kind TEXT NOT NULL,
                category TEXT NOT NULL,
                txn_date TEXT NOT NULL,
                payment_method TEXT,
                note TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        columns = [
            row["name"]
            for row in self.fetch_all(
                "PRAGMA table_info(transactions)"
            )
        ]

        if "payment" not in columns:
            self.execute("""
                ALTER TABLE transactions ADD COLUMN payment TEXT
            """)

        self.execute("""
            UPDATE transactions
            SET payment = payment_method
            WHERE payment IS NULL
        """)

        self.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                month TEXT NOT NULL,
                UNIQUE(category, month)
            )
        """)

        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_transactions_date
            ON transactions(txn_date)
        """)

        self.execute("""
            CREATE INDEX IF NOT EXISTS idx_transactions_category
            ON transactions(category)
        """)

    def insert_default_categories(self):

        categories = {
            "Income": [
                "Salary", "Business", "Freelance",
                "Investment", "Gift", "Other Income"
            ],
            "Expense": [
                "Food", "Shopping", "Transport", "Bills",
                "Rent", "Entertainment", "Health",
                "Education", "Travel", "Groceries",
                "Other Expense"
            ]
        }

        for kind, names in categories.items():
            for name in names:
                self.execute("""
                    INSERT OR IGNORE INTO categories (name, kind)
                    VALUES (?, ?)
                """, (name, kind))

    def get_categories(self, kind=None):

        if kind:
            return self.fetch_all("""
                SELECT name FROM categories
                WHERE kind=? ORDER BY name
            """, (kind,))

        return self.fetch_all("""
            SELECT name, kind FROM categories ORDER BY kind, name
        """)

    def add_category(self, name, kind):

        self.execute("""
            INSERT INTO categories (name, kind)
            VALUES (?, ?)
        """, (name.strip(), kind))

    def add_transaction(
        self, title, amount, kind, category,
        txn_date, payment, note=""
    ):

        self.execute("""
            INSERT INTO transactions (
                title, amount, kind, category,
                txn_date, payment_method, payment, note
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            title.strip(), float(amount), kind,
            category, str(txn_date), payment, payment, note
        ))

    def update_transaction(
        self, transaction_id, title, amount,
        kind, category, txn_date, payment, note=""
    ):

        self.execute("""
            UPDATE transactions
            SET title=?, amount=?, kind=?, category=?,
                txn_date=?, payment_method=?, payment=?, note=?
            WHERE id=?
        """, (
            title.strip(), float(amount), kind,
            category, str(txn_date), payment, payment,
            note, transaction_id
        ))

    def get_transaction(self, transaction_id):

        return self.fetch_one("""
            SELECT * FROM transactions WHERE id=?
        """, (transaction_id,))

    def delete_transaction(self, transaction_id):

        self.execute("""
            DELETE FROM transactions WHERE id=?
        """, (transaction_id,))

    def get_transactions(self, search="", kind="All"):

        query = """
            SELECT *,
            COALESCE(payment, payment_method, '') AS payment
            FROM transactions WHERE 1=1
        """

        parameters = []

        if search:
            query += """
                AND (title LIKE ? OR category LIKE ?
                OR payment_method LIKE ?)
            """

            value = f"%{search}%"
            parameters.extend([value, value, value])

        if kind and kind != "All":
            query += " AND kind=?"
            parameters.append(kind)

        query += " ORDER BY txn_date DESC, id DESC"

        return self.fetch_all(query, tuple(parameters))

    def get_summary(self, month=None):

        if month is None:
            month = date.today().strftime("%Y-%m")

        result = self.fetch_one("""
            SELECT
                COALESCE(SUM(
                    CASE WHEN kind='Income' THEN amount ELSE 0 END
                ), 0) AS total_income,

                COALESCE(SUM(
                    CASE WHEN kind='Expense' THEN amount ELSE 0 END
                ), 0) AS total_expense,

                COUNT(*) AS total_transactions

            FROM transactions
            WHERE substr(txn_date, 1, 7)=?
        """, (month,))

        result["balance"] = (
            result["total_income"] - result["total_expense"]
        )

        return result

    def get_monthly_summary(self, year):

        rows = self.fetch_all("""
            SELECT
                CAST(substr(txn_date, 6, 2) AS INTEGER) AS month,

                COALESCE(SUM(
                    CASE WHEN kind='Income' THEN amount ELSE 0 END
                ), 0) AS income,

                COALESCE(SUM(
                    CASE WHEN kind='Expense' THEN amount ELSE 0 END
                ), 0) AS expense

            FROM transactions
            WHERE substr(txn_date, 1, 4)=?
            GROUP BY substr(txn_date, 6, 2)
            ORDER BY month
        """, (str(year),))

        month_names = [
            "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
        ]

        return [
            {
                "month": month_names[int(row["month"]) - 1],
                "income": float(row["income"]),
                "expense": float(row["expense"])
            }
            for row in rows
        ]

    def get_category_summary(self, month=None):

        query = """
            SELECT category, SUM(amount) AS total
            FROM transactions
            WHERE kind='Expense'
        """

        parameters = []

        if month:
            query += " AND substr(txn_date, 1, 7)=?"
            parameters.append(month)

        query += " GROUP BY category ORDER BY total DESC"

        return self.fetch_all(query, tuple(parameters))

    def set_budget(self, category, amount, month):

        self.execute("""
            INSERT INTO budgets (category, amount, month)
            VALUES (?, ?, ?)

            ON CONFLICT(category, month)
            DO UPDATE SET amount=excluded.amount
        """, (category, float(amount), month))

    def get_budgets(self, month):

        return self.fetch_all("""
            SELECT
                budgets.id,
                budgets.category,
                budgets.amount,

                COALESCE(SUM(transactions.amount), 0) AS spent

            FROM budgets

            LEFT JOIN transactions
                ON transactions.category=budgets.category
                AND transactions.kind='Expense'
                AND substr(transactions.txn_date, 1, 7)=budgets.month

            WHERE budgets.month=?

            GROUP BY budgets.id, budgets.category, budgets.amount
            ORDER BY budgets.category
        """, (month,))

    def delete_budget(self, budget_id):

        self.execute("""
            DELETE FROM budgets WHERE id=?
        """, (budget_id,))

    def close(self):

        if self.connection:
            self.connection.close()
            self.connection = None
