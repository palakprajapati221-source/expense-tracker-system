
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib.units import inch
from datetime import datetime


def export_pdf(database, file_path):
    transactions = database.get_transactions()

    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=35,
        bottomMargin=35
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("Expense Tracker - Financial Report", styles["Title"])
    )
    elements.append(Spacer(1, 12))

    elements.append(
        Paragraph(
            f"Generated: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}",
            styles["Normal"]
        )
    )
    elements.append(Spacer(1, 20))

    summary = database.get_summary()

    summary_data = [
        ["Total Income", "Total Expense", "Balance"],
        [
            f"Rs. {summary['total_income']:,.2f}",
            f"Rs. {summary['total_expense']:,.2f}",
            f"Rs. {summary['balance']:,.2f}"
        ]
    ]

    summary_table = Table(summary_data, colWidths=[2.2 * inch] * 3)
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    elements.append(summary_table)
    elements.append(Spacer(1, 25))

    elements.append(
        Paragraph("Transaction Details", styles["Heading2"])
    )
    elements.append(Spacer(1, 10))

    data = [[
        "ID", "Title", "Amount", "Type",
        "Category", "Date", "Payment"
    ]]

    for txn in transactions:
        data.append([
            str(txn["id"]),
            str(txn["title"])[:25],
            f"Rs. {float(txn['amount']):,.2f}",
            str(txn["kind"]),
            str(txn["category"]),
            str(txn["txn_date"]),
            str(txn["payment"])
        ])

    table = Table(
        data,
        repeatRows=1,
        colWidths=[0.35*inch, 1.15*inch, 0.85*inch,
                   0.65*inch, 0.9*inch, 0.75*inch, 0.75*inch]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    elements.append(table)
    doc.build(elements)
