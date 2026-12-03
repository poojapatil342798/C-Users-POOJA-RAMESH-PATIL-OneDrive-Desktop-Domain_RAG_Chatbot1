
from io import BytesIO
from datetime import datetime

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def generate_pdf_report(
    document_names,
    total_pages,
    total_chunks,
    chat_history,
    response_times,
    evaluation_df
):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=20,
        spaceAfter=15
    )

    heading_style = styles["Heading2"]
    normal_style = styles["BodyText"]

    story = []

    # --------------------------------
    # TITLE
    # --------------------------------

    story.append(
        Paragraph(
            "DOMAIN-SPECIFIC RAG CHATBOT",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Project Performance and Evaluation Report",
            ParagraphStyle(
                "Subtitle",
                parent=normal_style,
                alignment=TA_CENTER
            )
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            normal_style
        )
    )

    story.append(Spacer(1, 20))

    # --------------------------------
    # PROJECT OVERVIEW
    # --------------------------------

    story.append(
        Paragraph("1. Project Overview", heading_style)
    )

    story.append(
        Paragraph(
            "The Domain-Specific RAG Chatbot is an AI-powered "
            "application that allows users to upload PDF documents "
            "and ask questions. It retrieves relevant document "
            "information and generates answers using a language model.",
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    # --------------------------------
    # DOCUMENT ANALYTICS
    # --------------------------------

    story.append(
        Paragraph("2. Document Analytics", heading_style)
    )

    document_data = [
        ["Metric", "Value"],
        ["PDF Documents", str(len(document_names))],
        ["Total Pages", str(total_pages)],
        ["Text Chunks", str(total_chunks)],
        [
            "Questions Asked",
            str(sum(
                1 for message in chat_history
                if message.get("role") == "user"
            ))
        ]
    ]

    document_table = Table(
        document_data,
        colWidths=[250, 180]
    )

    document_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
        ])
    )

    story.append(document_table)
    story.append(Spacer(1, 15))

    story.append(
        Paragraph("Uploaded Documents:", styles["Heading3"])
    )

    for filename in document_names:
        story.append(
            Paragraph(f"- {filename}", normal_style)
        )

    story.append(Spacer(1, 15))

    # --------------------------------
    # EVALUATION RESULTS
    # --------------------------------

    story.append(
        Paragraph("3. RAG Model Evaluation", heading_style)
    )

    if evaluation_df is not None and not evaluation_df.empty:

        total = len(evaluation_df)

        passed = (
            evaluation_df["status"].astype(str).str.upper() == "PASS"
        ).sum()

        failed = total - passed

        success_rate = (
            passed / total * 100 if total else 0
        )

        evaluation_data = [
            ["Metric", "Result"],
            ["Total Test Questions", str(total)],
            ["Successful Retrievals", str(passed)],
            ["Failed Retrievals", str(failed)],
            ["Retrieval Success Rate", f"{success_rate:.2f}%"]
        ]

        evaluation_table = Table(
            evaluation_data,
            colWidths=[250, 180]
        )

        evaluation_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ])
        )

        story.append(evaluation_table)
        story.append(Spacer(1, 12))

        story.append(
            Paragraph("Test Question Results:", styles["Heading3"])
        )

        test_data = [
            ["Question", "Expected Keyword", "Status"]
        ]

        for _, row in evaluation_df.iterrows():

            test_data.append([
                Paragraph(str(row["question"]), normal_style),
                Paragraph(str(row["expected_keyword"]), normal_style),
                str(row["status"])
            ])

        test_table = Table(
            test_data,
            colWidths=[230, 120, 80],
            repeatRows=1
        )

        test_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])
        )

        story.append(test_table)

    else:

        story.append(
            Paragraph(
                "No evaluation results are available.",
                normal_style
            )
        )

    story.append(Spacer(1, 20))

    # --------------------------------
    # RESPONSE TIME ANALYTICS
    # --------------------------------

    story.append(
        Paragraph("4. Chat Performance Analytics", heading_style)
    )

    if response_times:

        average_time = sum(response_times) / len(response_times)
        fastest_time = min(response_times)
        slowest_time = max(response_times)

        performance_data = [
            ["Metric", "Value"],
            ["Questions Answered", str(len(response_times))],
            ["Average Response Time", f"{average_time:.2f} seconds"],
            ["Fastest Response", f"{fastest_time:.2f} seconds"],
            ["Slowest Response", f"{slowest_time:.2f} seconds"]
        ]

        performance_table = Table(
            performance_data,
            colWidths=[250, 180]
        )

        performance_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ])
        )

        story.append(performance_table)

    else:

        story.append(
            Paragraph(
                "No response-time data is available.",
                normal_style
            )
        )

    story.append(Spacer(1, 20))

    # --------------------------------
    # CHAT HISTORY
    # --------------------------------

    story.append(
        Paragraph("5. Chat History", heading_style)
    )

    for message in chat_history:

        role = message.get("role", "")

        if role == "user":

            story.append(
                Paragraph(
                    f"<b>Question:</b> {str(message.get('content', ''))}",
                    normal_style
                )
            )

        elif role == "assistant":

            story.append(
                Paragraph(
                    f"<b>Answer:</b> {str(message.get('content', ''))}",
                    normal_style
                )
            )

            if "response_time" in message:

                story.append(
                    Paragraph(
                        f"Response Time: "
                        f"{message['response_time']:.2f} seconds",
                        normal_style
                    )
                )

            for source in message.get("sources", []):

                filename = source.get(
                    "source",
                    source.get("filename", "Unknown")
                )

                page = source.get("page", "Unknown")

                story.append(
                    Paragraph(
                        f"Source: {filename}, Page {page}",
                        normal_style
                    )
                )

            story.append(Spacer(1, 10))

    # --------------------------------
    # FOOTER
    # --------------------------------

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "End of Project Report",
            ParagraphStyle(
                "FooterText",
                parent=normal_style,
                alignment=TA_CENTER
            )
        )
    )

    pdf.build(story)

    buffer.seek(0)

    return buffer.getvalue()
