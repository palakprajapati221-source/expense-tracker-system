
from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView
)


class DashboardPage(QWidget):
    def __init__(self, database):
        super().__init__()
        self.database = database
        self.init_ui()
        self.refresh()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        heading = QLabel("Dashboard")
        heading.setObjectName("pageTitle")
        layout.addWidget(heading)

        subtitle = QLabel("Your financial overview at a glance")
        layout.addWidget(subtitle)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        self.income_card = self.create_card(
            "TOTAL INCOME", "₹ 0.00"
        )
        self.expense_card = self.create_card(
            "TOTAL EXPENSE", "₹ 0.00"
        )
        self.balance_card = self.create_card(
            "TOTAL BALANCE", "₹ 0.00"
        )
        self.count_card = self.create_card(
            "TRANSACTIONS", "0"
        )

        cards_layout.addWidget(self.income_card)
        cards_layout.addWidget(self.expense_card)
        cards_layout.addWidget(self.balance_card)
        cards_layout.addWidget(self.count_card)

        layout.addLayout(cards_layout)

        recent_heading = QLabel("Recent Transactions")
        recent_heading.setObjectName("sectionTitle")
        layout.addWidget(recent_heading)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Title", "Amount", "Type",
            "Category", "Date", "Payment"
        ])

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(300)

        layout.addWidget(self.table)

        layout.addStretch()

    def create_card(self, title, value):
        card = QFrame()
        card.setObjectName("dashboardCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)

        title_label = QLabel(title)
        title_label.setObjectName("cardTitle")

        value_label = QLabel(value)
        value_label.setObjectName("cardValue")

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)

        card.value_label = value_label

        return card

    def refresh(self):
        try:
            month = date.today().strftime("%Y-%m")
            summary = self.database.get_summary(month)

            self.income_card.value_label.setText(
                f"₹ {float(summary['total_income']):,.2f}"
            )

            self.expense_card.value_label.setText(
                f"₹ {float(summary['total_expense']):,.2f}"
            )

            self.balance_card.value_label.setText(
                f"₹ {float(summary['balance']):,.2f}"
            )

            self.count_card.value_label.setText(
                str(summary["total_transactions"])
            )

            transactions = self.database.get_transactions()

            self.table.setRowCount(0)

            for transaction in transactions[:10]:
                row = self.table.rowCount()
                self.table.insertRow(row)

                values = [
                    transaction["title"],
                    f"₹ {float(transaction['amount']):,.2f}",
                    transaction["kind"],
                    transaction["category"],
                    transaction["txn_date"],
                    transaction["payment"]
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )
                    self.table.setItem(row, column, item)

        except Exception as error:
            print("Dashboard refresh error:", error)

    def refresh_data(self):
        self.refresh()
