
import csv
from pathlib import Path

from PySide6.QtCore import Qt, QDate
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QMessageBox, QFileDialog, QDialog, QFormLayout,
    QDoubleSpinBox, QDateEdit, QTextEdit, QHeaderView
)

from ui.pdf_report import export_pdf


class TransactionDialog(QDialog):
    def __init__(self, database, transaction=None, parent=None):
        super().__init__(parent)
        self.database = database
        self.transaction = transaction

        self.setWindowTitle("Add Transaction" if transaction is None else "Edit Transaction")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.title_input = QLineEdit()
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(999999999)
        self.amount_input.setPrefix("₹ ")
        self.amount_input.setDecimals(2)

        self.kind_input = QComboBox()
        self.kind_input.addItems(["Expense", "Income"])

        self.category_input = QComboBox()

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())

        self.payment_input = QComboBox()
        self.payment_input.addItems([
            "Cash", "UPI", "Card", "Bank Transfer", "Other"
        ])

        self.note_input = QTextEdit()
        self.note_input.setMaximumHeight(75)

        form.addRow("Title:", self.title_input)
        form.addRow("Amount:", self.amount_input)
        form.addRow("Type:", self.kind_input)
        form.addRow("Category:", self.category_input)
        form.addRow("Date:", self.date_input)
        form.addRow("Payment:", self.payment_input)
        form.addRow("Note:", self.note_input)

        layout.addLayout(form)

        buttons = QHBoxLayout()
        save_button = QPushButton("Save Transaction")
        cancel_button = QPushButton("Cancel")

        save_button.clicked.connect(self.save_transaction)
        cancel_button.clicked.connect(self.reject)

        buttons.addWidget(save_button)
        buttons.addWidget(cancel_button)
        layout.addLayout(buttons)

        self.kind_input.currentTextChanged.connect(self.load_categories)

        if transaction:
            self.title_input.setText(str(transaction["title"]))
            self.amount_input.setValue(float(transaction["amount"]))
            self.kind_input.setCurrentText(transaction["kind"])
            self.date_input.setDate(
                QDate.fromString(str(transaction["txn_date"]), "yyyy-MM-dd")
            )
            self.payment_input.setCurrentText(transaction["payment"])
            self.note_input.setPlainText(transaction.get("note", ""))

        self.load_categories()

        if transaction:
            self.category_input.setCurrentText(transaction["category"])

    def load_categories(self):
        current = self.category_input.currentText()
        self.category_input.clear()

        categories = self.database.get_categories(
            self.kind_input.currentText()
        )

        for category in categories:
            if isinstance(category, dict):
                self.category_input.addItem(category["name"])
            else:
                self.category_input.addItem(str(category))

        if current:
            self.category_input.setCurrentText(current)

    def save_transaction(self):
        title = self.title_input.text().strip()
        amount = self.amount_input.value()
        kind = self.kind_input.currentText()
        category = self.category_input.currentText()
        txn_date = self.date_input.date().toString("yyyy-MM-dd")
        payment = self.payment_input.currentText()
        note = self.note_input.toPlainText().strip()

        if not title or amount <= 0 or not category:
            QMessageBox.warning(
                self, "Invalid Input",
                "Please enter title, valid amount and category."
            )
            return

        try:
            if self.transaction:
                self.database.update_transaction(
                    self.transaction["id"],
                    title, amount, kind, category,
                    txn_date, payment, note
                )
            else:
                self.database.add_transaction(
                    title, amount, kind, category,
                    txn_date, payment, note
                )

            self.accept()

        except Exception as error:
            QMessageBox.critical(self, "Error", str(error))


class TransactionsPage(QWidget):
    def __init__(self, database):
        super().__init__()
        self.database = database

        main_layout = QVBoxLayout(self)

        heading = QLabel("Transactions")
        heading.setObjectName("pageTitle")
        main_layout.addWidget(heading)

        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search transactions...")
        self.search_input.textChanged.connect(self.load_transactions)

        self.filter_input = QComboBox()
        self.filter_input.addItems(["All", "Income", "Expense"])
        self.filter_input.currentTextChanged.connect(self.load_transactions)

        add_button = QPushButton("+ Add Transaction")
        add_button.clicked.connect(self.add_transaction)

        edit_button = QPushButton("Edit")
        edit_button.clicked.connect(self.edit_transaction)

        delete_button = QPushButton("Delete")
        delete_button.clicked.connect(self.delete_transaction)

        export_button = QPushButton("Export CSV")
        export_button.clicked.connect(self.export_csv)

        pdf_button = QPushButton("Export PDF")
        pdf_button.clicked.connect(self.export_pdf_report)

        toolbar.addWidget(self.search_input)
        toolbar.addWidget(self.filter_input)
        toolbar.addWidget(add_button)
        toolbar.addWidget(edit_button)
        toolbar.addWidget(delete_button)
        toolbar.addWidget(export_button)
        toolbar.addWidget(pdf_button)

        main_layout.addLayout(toolbar)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Title", "Amount", "Type",
            "Category", "Date", "Payment"
        ])

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        main_layout.addWidget(self.table)

        self.load_transactions()

    def load_transactions(self):
        transactions = self.database.get_transactions(
            self.search_input.text(),
            self.filter_input.currentText()
        )

        self.table.setRowCount(0)

        for transaction in transactions:
            row = self.table.rowCount()
            self.table.insertRow(row)

            values = [
                transaction["id"],
                transaction["title"],
                f"₹ {float(transaction['amount']):,.2f}",
                transaction["kind"],
                transaction["category"],
                transaction["txn_date"],
                transaction["payment"]
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, column, item)

    def add_transaction(self):
        dialog = TransactionDialog(self.database, parent=self)
        if dialog.exec():
            self.refresh_all()

    def edit_transaction(self):
        row = self.table.currentRow()

        if row < 0:
            QMessageBox.warning(self, "Select", "Select a transaction first.")
            return

        transaction_id = int(self.table.item(row, 0).text())
        transaction = self.database.get_transaction(transaction_id)

        if not transaction:
            return

        dialog = TransactionDialog(self.database, transaction, self)
        if dialog.exec():
            self.refresh_all()

    def delete_transaction(self):
        row = self.table.currentRow()

        if row < 0:
            QMessageBox.warning(self, "Select", "Select a transaction first.")
            return

        transaction_id = int(self.table.item(row, 0).text())

        confirm = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this transaction?"
        )

        if confirm == QMessageBox.StandardButton.Yes:
            self.database.delete_transaction(transaction_id)
            self.refresh_all()

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Transactions",
            str(Path.home() / "expense_transactions.csv"),
            "CSV Files (*.csv)"
        )

        if not path:
            return

        try:
            transactions = self.database.get_transactions(
                self.search_input.text(),
                self.filter_input.currentText()
            )

            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow([
                    "ID", "Title", "Amount", "Type",
                    "Category", "Date", "Payment", "Note"
                ])

                for txn in transactions:
                    writer.writerow([
                        txn["id"], txn["title"], txn["amount"],
                        txn["kind"], txn["category"], txn["txn_date"],
                        txn["payment"], txn.get("note", "")
                    ])

            QMessageBox.information(
                self, "Success", "CSV exported successfully!"
            )

        except Exception as error:
            QMessageBox.critical(self, "Export Error", str(error))

    def export_pdf_report(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export PDF Report",
            str(Path.home() / "expense_report.pdf"),
            "PDF Files (*.pdf)"
        )

        if not path:
            return

        try:
            export_pdf(self.database, path)
            QMessageBox.information(
                self, "Success", "PDF report exported successfully!"
            )

        except Exception as error:
            QMessageBox.critical(self, "PDF Export Error", str(error))

    def refresh_all(self):
        self.load_transactions()

        main_window = self.window()
        if hasattr(main_window, "refresh_all"):
            main_window.refresh_all()
