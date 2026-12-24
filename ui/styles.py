
APP_STYLE = """
QMainWindow, QWidget {
    background-color: #F4F7FB;
    color: #1E293B;
    font-family: Segoe UI;
    font-size: 13px;
}

QLabel#pageTitle {
    font-size: 28px;
    font-weight: 700;
    color: #172554;
    padding: 8px 0px;
}

QLabel#sectionTitle {
    font-size: 19px;
    font-weight: 700;
    color: #172554;
    padding: 8px 0px;
}

QFrame#dashboardCard {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
}

QLabel#cardTitle {
    color: #64748B;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
}

QLabel#cardValue {
    color: #0F172A;
    font-size: 25px;
    font-weight: 700;
    padding-top: 8px;
}

QPushButton {
    background-color: #2563EB;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 10px 16px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #1D4ED8;
}

QPushButton:pressed {
    background-color: #1E40AF;
}

QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox {
    background-color: white;
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 9px;
    color: #1E293B;
    min-height: 20px;
}

QLineEdit:focus, QComboBox:focus,
QDateEdit:focus, QDoubleSpinBox:focus {
    border: 2px solid #3B82F6;
}

QTableWidget {
    background-color: white;
    alternate-background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 9px;
    gridline-color: #E2E8F0;
    selection-background-color: #DBEAFE;
    selection-color: #1E3A8A;
}

QHeaderView::section {
    background-color: #EAF0F8;
    color: #334155;
    padding: 11px;
    border: none;
    border-bottom: 1px solid #CBD5E1;
    font-weight: 700;
}

QTextEdit {
    background-color: white;
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 8px;
}

QScrollBar:vertical {
    background: #F1F5F9;
    width: 10px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #94A3B8;
    border-radius: 5px;
    min-height: 25px;
}

QScrollBar::handle:vertical:hover {
    background: #64748B;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}

QToolTip {
    background-color: #1E293B;
    color: white;
    border: none;
    padding: 6px;
}
"""
