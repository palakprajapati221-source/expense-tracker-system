
from datetime import datetime

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QSizePolicy,
)

from ui.dashboard import DashboardPage
from ui.transactions import TransactionsPage
from ui.budgets import BudgetsPage
from ui.analytics import AnalyticsPage


class MainWindow(QMainWindow):

    def __init__(self, database):
        super().__init__()

        self.database = database

        self.setWindowTitle("Expense Tracker | Personal Finance")
        self.setMinimumSize(1100, 700)
        self.resize(1450, 900)

        self.navigation_buttons = []
        self.current_page = "Dashboard"

        self.setup_ui()
        self.setup_pages()
        self.setup_connections()

        self.navigate_to(0)

    # ==========================================
    # MAIN UI
    # ==========================================

    def setup_ui(self):

        self.main_container = QWidget()
        self.main_container.setObjectName("MainContainer")

        self.setCentralWidget(self.main_container)

        self.main_layout = QHBoxLayout(self.main_container)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.create_sidebar()
        self.create_main_content()

    # ==========================================
    # SIDEBAR
    # ==========================================

    def create_sidebar(self):

        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(245)

        self.sidebar_layout = QVBoxLayout(self.sidebar)

        self.sidebar_layout.setContentsMargins(
            18, 28, 18, 22
        )

        self.sidebar_layout.setSpacing(8)

        # Logo

        logo_layout = QHBoxLayout()
        logo_layout.setSpacing(0)

        logo = QLabel("EXPENSE")
        logo.setObjectName("Logo")

        accent = QLabel("FLOW")
        accent.setObjectName("LogoAccent")

        logo_layout.addWidget(logo)
        logo_layout.addWidget(accent)
        logo_layout.addStretch()

        self.sidebar_layout.addLayout(logo_layout)

        subtitle = QLabel("PERSONAL FINANCE")
        subtitle.setObjectName("SidebarSubtitle")

        self.sidebar_layout.addWidget(subtitle)

        self.sidebar_layout.addSpacing(38)

        # Navigation heading

        navigation_label = QLabel("MAIN MENU")
        navigation_label.setObjectName("NavigationLabel")

        self.sidebar_layout.addWidget(navigation_label)
        self.sidebar_layout.addSpacing(12)

        # Navigation buttons

        navigation_items = [
            ("◫", "Dashboard"),
            ("⇄", "Transactions"),
            ("▣", "Budgets"),
            ("◷", "Analytics"),
        ]

        for index, (icon, title) in enumerate(navigation_items):

            button = QPushButton(f"   {icon}     {title}")

            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(47)

            button.clicked.connect(
                lambda checked=False, i=index: self.navigate_to(i)
            )

            self.navigation_buttons.append(button)

            self.sidebar_layout.addWidget(button)

        self.sidebar_layout.addStretch()

        # Bottom information card

        self.create_sidebar_bottom_card()

        self.main_layout.addWidget(self.sidebar)

    # ==========================================
    # SIDEBAR BOTTOM CARD
    # ==========================================

    def create_sidebar_bottom_card(self):

        card = QFrame()
        card.setObjectName("ContentCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 16, 14, 16)
        layout.setSpacing(9)

        heading = QLabel("Smart Finance")
        heading.setObjectName("CardTitle")

        description = QLabel(
            "Track your money.\n"
            "Manage your future."
        )

        description.setObjectName("CardSubtitle")
        description.setWordWrap(True)

        status = QLabel("●  FINANCIAL TRACKER")
        status.setStyleSheet(
            "color: #20D6A1; font-size: 10px; font-weight: 700;"
        )

        layout.addWidget(heading)
        layout.addWidget(description)
        layout.addSpacing(5)
        layout.addWidget(status)

        self.sidebar_layout.addWidget(card)

        footer = QLabel("Version 1.0.0")
        footer.setStyleSheet(
            "color: #64748B; font-size: 10px; padding-top: 12px;"
        )

        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.sidebar_layout.addWidget(footer)

    # ==========================================
    # MAIN CONTENT
    # ==========================================

    def create_main_content(self):

        self.content_container = QWidget()
        self.content_container.setObjectName("ContentArea")

        self.content_layout = QVBoxLayout(
            self.content_container
        )

        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)

        self.create_header()
        self.create_page_container()

        self.main_layout.addWidget(
            self.content_container,
            stretch=1
        )

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        self.header = QFrame()
        self.header.setObjectName("TopHeader")
        self.header.setFixedHeight(100)

        header_layout = QHBoxLayout(self.header)

        header_layout.setContentsMargins(
            30, 12, 30, 12
        )

        header_layout.setSpacing(15)

        # Left side

        title_layout = QVBoxLayout()
        title_layout.setSpacing(5)

        self.page_title = QLabel("Dashboard")
        self.page_title.setObjectName("PageTitle")

        self.page_subtitle = QLabel(
            "Welcome to your personal finance dashboard."
        )

        self.page_subtitle.setObjectName("PageSubtitle")

        title_layout.addWidget(self.page_title)
        title_layout.addWidget(self.page_subtitle)

        header_layout.addLayout(title_layout)

        header_layout.addStretch()

        # Date

        self.date_label = QLabel(
            datetime.now().strftime("%d %B %Y")
        )

        self.date_label.setObjectName("HeaderDate")

        header_layout.addWidget(self.date_label)

        # Profile

        self.profile_button = QPushButton("PP")
        self.profile_button.setObjectName("ProfileButton")
        self.profile_button.setFixedSize(42, 42)

        header_layout.addWidget(self.profile_button)

        self.content_layout.addWidget(self.header)

    # ==========================================
    # PAGE CONTAINER
    # ==========================================

    def create_page_container(self):

        self.page_stack = QStackedWidget()

        self.page_stack.setObjectName("PageContent")

        self.page_stack.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        self.content_layout.addWidget(
            self.page_stack,
            stretch=1
        )

    # ==========================================
    # INITIALIZE APPLICATION PAGES
    # ==========================================

    def setup_pages(self):

        self.dashboard_page = DashboardPage(
            self.database
        )

        self.transactions_page = TransactionsPage(
            self.database
        )

        self.budgets_page = BudgetsPage(
            self.database
        )

        self.analytics_page = AnalyticsPage(
            self.database
        )

        self.pages = [

            self.dashboard_page,
            self.transactions_page,
            self.budgets_page,
            self.analytics_page

        ]

        for page in self.pages:
            self.page_stack.addWidget(page)

    # ==========================================
    # CONNECTIONS
    # ==========================================

    def setup_connections(self):

        self.profile_button.clicked.connect(
            self.show_profile_info
        )

    # ==========================================
    # NAVIGATION
    # ==========================================

    def navigate_to(self, index):

        if index < 0 or index >= len(self.pages):
            return

        self.page_stack.setCurrentIndex(index)

        for button_index, button in enumerate(
            self.navigation_buttons
        ):

            button.setChecked(button_index == index)

        page_titles = [
            "Dashboard",
            "Transactions",
            "Budgets",
            "Analytics"
        ]

        page_subtitles = [
            "Welcome to your personal finance dashboard.",
            "Manage and track all your transactions.",
            "Plan your monthly spending and savings.",
            "Understand your financial performance."
        ]

        self.current_page = page_titles[index]

        self.page_title.setText(page_titles[index])
        self.page_subtitle.setText(page_subtitles[index])

        self.refresh_current_page()

    # ==========================================
    # REFRESH CURRENT PAGE
    # ==========================================

    def refresh_current_page(self):

        current_widget = self.page_stack.currentWidget()

        if hasattr(current_widget, "refresh_data"):
            current_widget.refresh_data()

    # ==========================================
    # REFRESH ALL PAGES
    # ==========================================

    def refresh_all(self):

        for page in self.pages:

            if hasattr(page, "refresh_data"):
                page.refresh_data()

    # ==========================================
    # PROFILE INFORMATION
    # ==========================================

    def show_profile_info(self):

        from PySide6.QtWidgets import QMessageBox

        QMessageBox.information(
            self,
            "ExpenseFlow Profile",
            "ExpenseFlow Personal Finance\n\n"
            "Desktop Application\n"
            "Version 1.0.0"
        )

    # ==========================================
    # WINDOW RESIZE
    # ==========================================

    def resizeEvent(self, event):

        super().resizeEvent(event)

        self.date_label.setText(
            datetime.now().strftime("%d %B %Y")
        )

