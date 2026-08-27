"""Generate the final PDF report from the latest evaluation outputs."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


REPORTS = Path("reports")
OUTPUT = REPORTS / "Oracle_DBA_Agentic_RAG_Report.pdf"


def read_rows() -> list[dict[str, str]]:
    csv_path = REPORTS / "evaluation_results.csv"
    if csv_path.exists():
        with csv_path.open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    json_path = REPORTS / "evaluation_results.json"
    if json_path.exists():
        return json.loads(json_path.read_text(encoding="utf-8"))

    return []


def avg(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def build_report() -> None:
    REPORTS.mkdir(exist_ok=True)
    rows = read_rows()
    simple_rows = [row for row in rows if row.get("type") == "simple"]
    complex_rows = [row for row in rows if row.get("type") == "complex"]
    response_times = [float(row.get("response_time_seconds") or 0) for row in rows]
    relevance_scores = [float(row.get("relevance_score") or 0) for row in rows]

    styles = getSampleStyleSheet()
    title = styles["Title"]
    heading = styles["Heading2"]
    body = styles["BodyText"]
    body.leading = 14

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=1.6 * cm,
        leftMargin=1.6 * cm,
        topMargin=1.4 * cm,
        bottomMargin=1.4 * cm,
        title="Oracle DBA Agentic RAG Report",
    )

    story = [
        Paragraph("Oracle DBA Agentic RAG", title),
        Paragraph("Final evaluation report", styles["Heading3"]),
        Paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}", body),
        Spacer(1, 0.4 * cm),
        Paragraph("1. Project Objective", heading),
        Paragraph(
            "This project builds an Agentic RAG assistant for Oracle Database Administration. "
            "The assistant answers questions about Oracle architecture, RMAN backup and recovery, "
            "tablespaces, datafiles, and ASM by retrieving information from the PDF document base.",
            body,
        ),
        Spacer(1, 0.25 * cm),
        Paragraph("2. Document Base", heading),
        Paragraph(
            "The document base contains three PDF files stored in data/documents: "
            "oracle_architecture_and_administration.pdf, backup_and_recovery_strategies.pdf, "
            "and tablespaces_datafiles_asm_management.pdf. The system loads PDF pages, splits them "
            "into chunks, and keeps metadata such as PDF name and page number.",
            body,
        ),
        Spacer(1, 0.25 * cm),
        Paragraph("3. Agentic RAG Graph", heading),
        Paragraph(
            "The LangGraph workflow uses state and memory. It starts with a planner node, retrieves "
            "documents, grades relevance, optionally rewrites weak queries, generates the answer, "
            "and updates memory. The Mermaid graph is exported to reports/graph.mmd.",
            body,
        ),
        Spacer(1, 0.25 * cm),
        Paragraph("4. Tools Created", heading),
        Paragraph(
            "The project includes an Oracle DBA retrieval tool and a diagnostic checklist tool. "
            "The retrieval tool searches the PDF-derived knowledge base. The checklist tool adds "
            "DBA-oriented operational notes for topics such as RMAN, ASM, tablespaces, and instance memory.",
            body,
        ),
        Spacer(1, 0.25 * cm),
        Paragraph("5. Evaluation Summary", heading),
    ]

    summary_table = Table(
        [
            ["Metric", "Value"],
            ["Total questions", str(len(rows))],
            ["Simple questions", str(len(simple_rows))],
            ["Complex questions", str(len(complex_rows))],
            ["Average response time", f"{avg(response_times):.3f} seconds"],
            ["Average relevance score", f"{avg(relevance_scores):.3f}"],
        ],
        colWidths=[7 * cm, 8 * cm],
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#b91c1c")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#fff5f5")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.extend([summary_table, Spacer(1, 0.3 * cm)])

    story.extend(
        [
            Paragraph("6. Quality Analysis", heading),
            Paragraph(
                "Simple questions are expected to produce short and direct answers. Complex questions "
                "are expected to produce longer answers with explanation and DBA steps. The relevance "
                "score and retrieved document list in the CSV/JSON files are used to check whether the "
                "system found the correct source documents.",
                body,
            ),
            Spacer(1, 0.25 * cm),
            Paragraph("7. Deliverables", heading),
            Paragraph(
                "Generated deliverables: evaluation_results.csv, evaluation_results.json, graph.mmd, "
                "Oracle_DBA_Agentic_RAG_Report.pdf, and simulation_video.gif.",
                body,
            ),
            Spacer(1, 0.25 * cm),
            Paragraph("8. Conclusion", heading),
            Paragraph(
                "The system respects the requested steps: document base construction, LLM layer, tools, "
                "LangGraph architecture with state and memory, graph visualization, and evaluation on "
                "10 simple and 10 complex questions.",
                body,
            ),
        ]
    )

    doc.build(story)
    print(f"Report generated: {OUTPUT}")


if __name__ == "__main__":
    build_report()
