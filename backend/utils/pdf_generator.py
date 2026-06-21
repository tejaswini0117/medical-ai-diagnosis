from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)


def make_style(name, **kw):
    return ParagraphStyle(name, **kw)


def generate_pdf_report(result_data: dict) -> bytes:
    """
    Generate a professional PDF report.

    Args:
        result_data (dict)

    Returns:
        bytes
    """

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    report_id = result_data.get("report_id", "UNKNOWN")
    prediction = result_data.get("prediction", "Unknown")
    confidence = result_data.get("confidence", 0)
    probabilities = result_data.get("all_probabilities", {})
    report_text = result_data.get("report_text", "")
    disclaimer = result_data.get("disclaimer", "")

    navy = HexColor("#1a2744")
    blue = HexColor("#4a90d9")
    green = HexColor("#27ae60")
    red = HexColor("#e74c3c")

    styles = {
        "title": make_style(
            "Title",
            fontSize=24,
            leading=28,
            alignment=TA_CENTER,
            textColor=navy,
            spaceAfter=10,
        ),
        "subtitle": make_style(
            "Subtitle",
            fontSize=11,
            alignment=TA_CENTER,
            textColor=colors.grey,
        ),
        "section": make_style(
            "Section",
            fontSize=16,
            leading=20,
            textColor=navy,
            spaceAfter=8,
        ),
        "body": make_style(
            "Body",
            fontSize=10,
            leading=16,
        ),
        "footer": make_style(
            "Footer",
            fontSize=9,
            alignment=TA_CENTER,
            textColor=colors.grey,
        ),
    }

    elements = []

    # ==================================================
    # HEADER
    # ==================================================

    elements.append(
        Paragraph("⚕ MediScan AI", styles["title"])
    )

    elements.append(
        Paragraph(
            "AI-Powered Chest X-Ray Diagnosis Report",
            styles["subtitle"]
        )
    )

    elements.append(Spacer(1, 8))

    elements.append(
        Paragraph(
            f"<b>Report ID:</b> {report_id}",
            styles["body"]
        )
    )

    elements.append(
        Paragraph(
            f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles["body"]
        )
    )

    elements.append(Spacer(1, 8))

    elements.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=navy
        )
    )

    elements.append(Spacer(1, 15))

    # ==================================================
    # PRIMARY FINDING
    # ==================================================

    finding_color = green if prediction == "Normal" else red

    elements.append(
        Paragraph(
            "PRIMARY FINDING",
            styles["section"]
        )
    )

    elements.append(
        Paragraph(
            f"<font color='{finding_color.hexval()}'><b>{prediction}</b></font>",
            make_style(
                "Finding",
                fontSize=22,
                textColor=finding_color,
            )
        )
    )

    elements.append(
        Paragraph(
            f"<font color='{blue.hexval()}'><b>Confidence: {confidence}%</b></font>",
            styles["body"]
        )
    )

    elements.append(Spacer(1, 15))

    # ==================================================
    # CLASS PROBABILITIES
    # ==================================================

    elements.append(
        Paragraph(
            "CLASS PROBABILITIES",
            styles["section"]
        )
    )

    table_data = [["Class", "Probability (%)"]]

    for class_name, value in probabilities.items():
        table_data.append([
            class_name,
            f"{value}%"
        ])

    prob_table = Table(
        table_data,
        colWidths=[220, 180]
    )

    prob_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.whitesmoke, colors.lightgrey]),
            ("ALIGN", (1, 0), (1, -1), "CENTER"),
        ])
    )

    elements.append(prob_table)

    elements.append(Spacer(1, 15))

    # ==================================================
    # AI REPORT
    # ==================================================

    elements.append(
        Paragraph(
            "AI REPORT",
            styles["section"]
        )
    )

    formatted_report = report_text.replace(
        "\n",
        "<br/>"
    )

    elements.append(
        Paragraph(
            formatted_report,
            styles["body"]
        )
    )

    elements.append(Spacer(1, 15))

    # ==================================================
    # DISCLAIMER BOX
    # ==================================================

    warning_table = Table(
        [[
            "<b>WARNING:</b><br/>"
            "This report is generated by an AI system and "
            "must not be considered a medical diagnosis. "
            "Always consult a qualified healthcare professional."
        ]],
        colWidths=[430]
    )

    warning_table.setStyle(
        TableStyle([
            ("BOX", (0, 0), (-1, -1), 2, red),
            ("TEXTCOLOR", (0, 0), (-1, -1), red),
            ("BACKGROUND", (0, 0), (-1, -1), colors.whitesmoke),
            ("PADDING", (0, 0), (-1, -1), 10),
        ])
    )

    elements.append(warning_table)

    elements.append(Spacer(1, 15))

    if disclaimer:
        elements.append(
            Paragraph(
                disclaimer,
                styles["body"]
            )
        )

        elements.append(Spacer(1, 10))

    # ==================================================
    # FOOTER
    # ==================================================

    elements.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.grey
        )
    )

    elements.append(Spacer(1, 8))

    elements.append(
        Paragraph(
            (
                "Powered by MediScan AI | "
                "B.Tech CSE Major Project<br/>"
                f"Generated on {datetime.now().strftime('%d %b %Y')}"
            ),
            styles["footer"]
        )
    )

    doc.build(elements)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes