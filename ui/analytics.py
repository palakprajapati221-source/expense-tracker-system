
import calendar
from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPen, QColor, QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QFrame, QComboBox, QProgressBar
)


class AnalyticsBarChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.setMinimumHeight(280)

    def set_data(self, data):
        self.data = data
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()

        left, right = 55, width - 20
        top, bottom = 20, height - 45
        chart_height = bottom - top
        chart_width = right - left

        if not self.data:
            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "No transaction data available"
            )
            painter.end()
            return

        max_value = max(
            max(float(row["income"]), float(row["expense"]))
            for row in self.data
        )
        scale_max = max(max_value * 1.2, 1)

        painter.setFont(QFont("Arial", 9))

        for i in range(5):
            y = bottom - chart_height * i / 4

            painter.setPen(QPen(QColor("#263244"), 1))
            painter.drawLine(left, int(y), right, int(y))

            value = scale_max * i / 4
            painter.setPen(QColor("#94A3B8"))
            painter.drawText(
                2, int(y - 7), 45, 15,
                Qt.AlignmentFlag.AlignRight,
                f"{value / 1000:.0f}k"
            )

        group_width = chart_width / 12
        bar_width = min(12, group_width * 0.25)

        for index, row in enumerate(self.data):
            center = left + group_width * (index + 0.5)

            income_height = (
                chart_height * float(row["income"]) / scale_max
            )
            expense_height = (
                chart_height * float(row["expense"]) / scale_max
            )

            painter.setPen(Qt.PenStyle.NoPen)

            painter.setBrush(QColor("#34D399"))
            painter.drawRoundedRect(
                int(center - bar_width - 2),
                int(bottom - income_height),
                int(bar_width),
                max(0, int(income_height)),
                3, 3
            )

            painter.setBrush(QColor("#F87171"))
            painter.drawRoundedRect(
                int(center + 2),
                int(bottom - expense_height),
                int(bar_width),
                max(0, int(expense_height)),
                3, 3
            )

            painter.setPen(QColor("#94A3B8"))
            painter.drawText(
                int(center - group_width / 2),
                bottom + 10,
                int(group_width),
                20,
                Qt.AlignmentFlag.AlignCenter,
                row["month"]
            )

        painter.end()


class AnalyticsCard(QFrame):
    def __init__(self, heading, value, subtitle=""):
        super().__init__()

        self.setObjectName("statCard")

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        heading_label = QLabel(heading)
        heading_label.setStyleSheet("color: #94A3B8;")

        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(
            "font-size: 24px; font-weight: 800;"
        )

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setStyleSheet("color: #94A3B8;")

        layout.addWidget(heading_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.subtitle_label)


class CategoryAnalytics(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(14)

    def set_data(self, data):
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        if not data:
            empty = QLabel("No expense data available for this period.")
            empty.setStyleSheet("color: #94A3B8;")
            self.layout.addWidget(empty)
            return

        total = sum(float(item["total"]) for item in data)

        for item in data:
            amount = float(item["total"])
            percentage = amount / total * 100 if total else 0

            top = QHBoxLayout()

            category = QLabel(item["category"])
            value = QLabel(
                f"₹{amount:,.2f}  ({percentage:.1f}%)"
            )
            value.setStyleSheet("color: #94A3B8;")

            top.addWidget(category)
            top.addStretch()
            top.addWidget(value)

            progress = QProgressBar()
            progress.setRange(0, 100)
            progress.setValue(int(percentage))
            progress.setTextVisible(False)
            progress.setFixedHeight(8)
            progress.setStyleSheet("""
                QProgressBar {
                    background-color: #263244;
                    border: none;
                    border-radius: 4px;
                }
                QProgressBar::chunk {
                    background-color: #34D399;
                    border-radius: 4px;
                }
            """)

            wrapper = QWidget()
            wrapper_layout = QVBoxLayout(wrapper)
            wrapper_layout.setContentsMargins(0, 0, 0, 0)
            wrapper_layout.addLayout(top)
            wrapper_layout.addWidget(progress)

            self.layout.addWidget(wrapper)


class AnalyticsPage(QWidget):
    def __init__(self, database):
        super().__init__()

        self.database = database
        self.selected_year = date.today().year

        self.setup_ui()
        self.refresh()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 24, 28, 24)
        main_layout.setSpacing(20)

        header = QHBoxLayout()

        title_section = QVBoxLayout()

        title = QLabel("Financial Analytics")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Understand your income, expenses and savings."
        )
        subtitle.setObjectName("pageSubtitle")

        title_section.addWidget(title)
        title_section.addWidget(subtitle)

        header.addLayout(title_section)
        header.addStretch()

        self.year_filter = QComboBox()

        current_year = date.today().year

        for year in range(current_year - 4, current_year + 1):
            self.year_filter.addItem(str(year))

        self.year_filter.setCurrentText(str(current_year))
        self.year_filter.currentTextChanged.connect(
            self.change_year
        )

        header.addWidget(self.year_filter)
        main_layout.addLayout(header)

        cards = QGridLayout()
        cards.setSpacing(14)

        self.income_card = AnalyticsCard(
            "Total Income", "₹0.00", "Selected year"
        )
        self.expense_card = AnalyticsCard(
            "Total Expenses", "₹0.00", "Selected year"
        )
        self.savings_card = AnalyticsCard(
            "Net Savings", "₹0.00", "Income minus expenses"
        )
        self.rate_card = AnalyticsCard(
            "Savings Rate", "0%", "Of total income"
        )

        cards.addWidget(self.income_card, 0, 0)
        cards.addWidget(self.expense_card, 0, 1)
        cards.addWidget(self.savings_card, 0, 2)
        cards.addWidget(self.rate_card, 0, 3)

        main_layout.addLayout(cards)

        chart_card = QFrame()
        chart_card.setObjectName("statCard")

        chart_layout = QVBoxLayout(chart_card)

        chart_title = QLabel("Income vs Expenses")
        chart_title.setStyleSheet(
            "font-size: 17px; font-weight: 700;"
        )

        legend = QHBoxLayout()
        legend.addWidget(QLabel("🟢 Income"))
        legend.addWidget(QLabel("🔴 Expenses"))
        legend.addStretch()

        self.chart = AnalyticsBarChart()

        chart_layout.addWidget(chart_title)
        chart_layout.addLayout(legend)
        chart_layout.addWidget(self.chart)

        main_layout.addWidget(chart_card)

        category_card = QFrame()
        category_card.setObjectName("statCard")

        category_layout = QVBoxLayout(category_card)

        category_title = QLabel("Expense Breakdown")
        category_title.setStyleSheet(
            "font-size: 17px; font-weight: 700;"
        )

        self.category_filter = QComboBox()
        self.category_filter.addItem("All Months")

        for month in range(1, 13):
            self.category_filter.addItem(
                calendar.month_name[month]
            )

        self.category_filter.currentIndexChanged.connect(
            self.refresh_categories
        )

        self.category_chart = CategoryAnalytics()

        category_layout.addWidget(category_title)
        category_layout.addWidget(self.category_filter)
        category_layout.addWidget(self.category_chart)

        main_layout.addWidget(category_card)
        main_layout.addStretch()

    def change_year(self, year):
        if not year:
            return

        self.selected_year = int(year)
        self.refresh()

    def refresh_categories(self):
        month_index = self.category_filter.currentIndex()

        if month_index == 0:
            month = None
        else:
            month = f"{self.selected_year}-{month_index:02d}"

        data = self.database.get_category_summary(month)
        self.category_chart.set_data(data)

    def refresh(self):
        rows = self.database.get_monthly_summary(
            self.selected_year
        )

        monthly_data = {
            row["month"]: row for row in rows
        }

        chart_data = []

        for month_number in range(1, 13):
            month_name = calendar.month_abbr[month_number]
            row = monthly_data.get(month_name, {})

            chart_data.append({
                "month": month_name,
                "income": float(row.get("income", 0)),
                "expense": float(row.get("expense", 0))
            })

        total_income = sum(
            row["income"] for row in chart_data
        )
        total_expense = sum(
            row["expense"] for row in chart_data
        )

        savings = total_income - total_expense

        savings_rate = (
            savings / total_income * 100
            if total_income else 0
        )

        self.income_card.value_label.setText(
            f"₹{total_income:,.2f}"
        )
        self.expense_card.value_label.setText(
            f"₹{total_expense:,.2f}"
        )
        self.savings_card.value_label.setText(
            f"₹{savings:,.2f}"
        )
        self.rate_card.value_label.setText(
            f"{savings_rate:.1f}%"
        )

        self.chart.set_data(chart_data)
        self.refresh_categories()
