
from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGridLayout, QComboBox, QDoubleSpinBox,
    QDialog, QDialogButtonBox, QMessageBox, QProgressBar,
    QScrollArea
)


class BudgetDialog(QDialog):
    def __init__(self, database, budget=None, parent=None):
        super().__init__(parent)

        self.database = database
        self.budget = budget

        self.setWindowTitle("Set Monthly Budget")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.setSpacing(18)

        title = QLabel("Set Category Budget")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        category_label = QLabel("Expense Category")
        layout.addWidget(category_label)

        self.category_input = QComboBox()
        self.category_input.addItems([
            item["name"]
            for item in self.database.get_categories("Expense")
        ])
        layout.addWidget(self.category_input)

        amount_label = QLabel("Monthly Spending Limit (₹)")
        layout.addWidget(amount_label)

        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(1, 100000000)
        self.amount_input.setDecimals(2)
        self.amount_input.setPrefix("₹ ")
        self.amount_input.setValue(5000)
        layout.addWidget(self.amount_input)

        if budget:
            self.category_input.setCurrentText(budget["category"])
            self.category_input.setEnabled(False)
            self.amount_input.setValue(float(budget["amount"]))

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def get_data(self):
        return {
            "category": self.category_input.currentText(),
            "amount": self.amount_input.value()
        }


class BudgetCard(QFrame):
    def __init__(self, budget, parent=None):
        super().__init__(parent)

        self.setObjectName("statCard")
        self.setMinimumHeight(170)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        top = QHBoxLayout()

        category = QLabel(budget["category"])
        category.setStyleSheet(
            "font-size: 16px; font-weight: 700;"
        )

        percentage = float(budget.get("percentage", 0))

        status = QLabel(
            "Over Budget" if percentage >= 100
            else "Near Limit" if percentage >= 80
            else "On Track"
        )

        status_color = (
            "#F87171" if percentage >= 100
            else "#FBBF24" if percentage >= 80
            else "#34D399"
        )

        status.setStyleSheet(
            f"color: {status_color}; font-weight: 700;"
        )

        top.addWidget(category)
        top.addStretch()
        top.addWidget(status)

        layout.addLayout(top)

        amount_row = QHBoxLayout()

        spent = QLabel(
            f'₹{float(budget["spent"]):,.2f} spent'
        )

        limit = QLabel(
            f'₹{float(budget["amount"]):,.2f} limit'
        )

        spent.setStyleSheet(
            "font-size: 14px; font-weight: 700;"
        )

        limit.setStyleSheet(
            "color: #94A3B8;"
        )

        amount_row.addWidget(spent)
        amount_row.addStretch()
        amount_row.addWidget(limit)

        layout.addLayout(amount_row)

        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(min(int(percentage), 100))
        progress.setTextVisible(False)
        progress.setFixedHeight(9)

        if percentage >= 100:
            color = "#F87171"
        elif percentage >= 80:
            color = "#FBBF24"
        else:
            color = "#34D399"

        progress.setStyleSheet(f"""
            QProgressBar {{
                background-color: #263244;
                border: none;
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
        """)

        layout.addWidget(progress)

        remaining = float(budget["amount"]) - float(
            budget["spent"]
        )

        remaining_label = QLabel(
            f"₹{abs(remaining):,.2f} "
            + ("over budget" if remaining < 0 else "remaining")
        )

        remaining_label.setStyleSheet(
            f"color: {color}; font-weight: 600;"
        )

        layout.addWidget(remaining_label)


class BudgetsPage(QWidget):
    def __init__(self, database):
        super().__init__()

        self.database = database
        self.current_month = date.today().strftime("%Y-%m")

        self.setup_ui()
        self.refresh()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 24, 28, 24)
        main_layout.setSpacing(22)

        header = QHBoxLayout()

        title_section = QVBoxLayout()

        title = QLabel("Monthly Budgets")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Control your spending and stay within your limits."
        )
        subtitle.setObjectName("pageSubtitle")

        title_section.addWidget(title)
        title_section.addWidget(subtitle)

        header.addLayout(title_section)
        header.addStretch()

        self.add_button = QPushButton("+  Set Budget")
        self.add_button.setObjectName("primaryButton")
        self.add_button.clicked.connect(self.add_budget)

        header.addWidget(self.add_button)

        main_layout.addLayout(header)

        summary = QGridLayout()
        summary.setSpacing(16)

        self.total_budget = self.create_summary_card(
            "Total Budget", "₹0.00"
        )

        self.total_spent = self.create_summary_card(
            "Total Spent", "₹0.00"
        )

        self.remaining = self.create_summary_card(
            "Remaining", "₹0.00"
        )

        summary.addWidget(self.total_budget, 0, 0)
        summary.addWidget(self.total_spent, 0, 1)
        summary.addWidget(self.remaining, 0, 2)

        main_layout.addLayout(summary)

        section_header = QHBoxLayout()

        section_title = QLabel("Category Budgets")
        section_title.setStyleSheet(
            "font-size: 18px; font-weight: 700;"
        )

        self.month_label = QLabel(
            date.today().strftime("%B %Y")
        )
        self.month_label.setStyleSheet(
            "color: #94A3B8; font-weight: 600;"
        )

        section_header.addWidget(section_title)
        section_header.addStretch()
        section_header.addWidget(self.month_label)

        main_layout.addLayout(section_header)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.budget_container = QWidget()
        self.budget_layout = QGridLayout(self.budget_container)
        self.budget_layout.setSpacing(16)
        self.budget_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll.setWidget(self.budget_container)

        main_layout.addWidget(self.scroll)

    def create_summary_card(self, heading, value):
        card = QFrame()
        card.setObjectName("statCard")

        layout = QVBoxLayout(card)
        layout.setSpacing(10)

        label = QLabel(heading)
        label.setStyleSheet("color: #94A3B8;")

        value_label = QLabel(value)
        value_label.setStyleSheet(
            "font-size: 23px; font-weight: 800;"
        )

        layout.addWidget(label)
        layout.addWidget(value_label)

        card.value_label = value_label

        return card

    def refresh(self):
        budgets = self.database.get_budgets(self.current_month)

        total_budget = sum(
            float(item["amount"]) for item in budgets
        )

        total_spent = sum(
            float(item["spent"]) for item in budgets
        )

        remaining = total_budget - total_spent

        self.total_budget.value_label.setText(
            f"₹{total_budget:,.2f}"
        )

        self.total_spent.value_label.setText(
            f"₹{total_spent:,.2f}"
        )

        self.remaining.value_label.setText(
            f"₹{remaining:,.2f}"
        )

        while self.budget_layout.count():
            item = self.budget_layout.takeAt(0)
            widget = item.widget()

            if widget:
                widget.deleteLater()

        if not budgets:
            empty = QLabel(
                "No budgets created yet.\n"
                "Click '+ Set Budget' to create your first budget."
            )

            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(
                "color: #94A3B8; font-size: 15px; padding: 40px;"
            )

            self.budget_layout.addWidget(empty, 0, 0)
            return

        for index, budget in enumerate(budgets):
            amount = float(budget["amount"])
            spent = float(budget["spent"])

            budget["percentage"] = (
                (spent / amount) * 100 if amount > 0 else 0
            )

            card = QFrame()
            card.setObjectName("statCard")

            card_layout = QVBoxLayout(card)
            card_layout.setSpacing(12)

            budget_display = BudgetCard(budget)
            card_layout.addWidget(budget_display)

            actions = QHBoxLayout()

            edit_button = QPushButton("Edit")
            edit_button.setObjectName("secondaryButton")
            edit_button.clicked.connect(
                lambda checked=False, b=budget: self.edit_budget(b)
            )

            delete_button = QPushButton("Delete")
            delete_button.setObjectName("dangerButton")
            delete_button.clicked.connect(
                lambda checked=False, b=budget: self.delete_budget(b)
            )

            actions.addWidget(edit_button)
            actions.addWidget(delete_button)

            card_layout.addLayout(actions)

            self.budget_layout.addWidget(
                card, index // 2, index % 2
            )

    def add_budget(self):
        dialog = BudgetDialog(self.database, parent=self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            self.database.set_budget(
                data["category"],
                data["amount"],
                self.current_month
            )

            self.refresh()
            self.window().refresh_all()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Budget Error",
                str(error)
            )

    def edit_budget(self, budget):
        dialog = BudgetDialog(
            self.database,
            budget=budget,
            parent=self
        )

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            self.database.set_budget(
                data["category"],
                data["amount"],
                self.current_month
            )

            self.refresh()
            self.window().refresh_all()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Budget Error",
                str(error)
            )

    def delete_budget(self, budget):
        answer = QMessageBox.question(
            self,
            "Delete Budget",
            f'Delete budget for "{budget["category"]}"?',
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.database.delete_budget(budget["id"])

            self.refresh()
            self.window().refresh_all()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Delete Error",
                str(error)
            )
