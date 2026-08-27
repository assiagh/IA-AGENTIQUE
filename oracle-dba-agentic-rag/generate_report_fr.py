"""Genere le rapport final en francais pour le projet Oracle DBA Agentic RAG."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


REPORTS = Path("reports")
OUTPUT = REPORTS / "Rapport_Oracle_DBA_Agentic_RAG_FR.pdf"


def paragraph(text: str, style):
    return Paragraph(escape(text), style)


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


def short_answer(answer: str, limit: int = 180) -> str:
    cleaned = " ".join((answer or "").replace("Answer:", "").split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3].rstrip() + "..."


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
    subheading = styles["Heading3"]
    body = styles["BodyText"]
    body.leading = 14

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=1.6 * cm,
        leftMargin=1.6 * cm,
        topMargin=1.4 * cm,
        bottomMargin=1.4 * cm,
        title="Rapport Oracle DBA Agentic RAG",
    )

    story = [
        paragraph("Oracle DBA Agentic RAG", title),
        paragraph("Rapport final du projet", subheading),
        paragraph(f"Date de generation : {datetime.now().strftime('%Y-%m-%d %H:%M')}", body),
        Spacer(1, 0.4 * cm),
        paragraph("1. Introduction", heading),
        paragraph(
            "Ce projet consiste a developper un systeme Agentic RAG applique a l'administration "
            "des bases de donnees Oracle. L'objectif est de construire un assistant capable de "
            "repondre a des questions DBA en exploitant une base documentaire composee de fichiers PDF.",
            body,
        ),
        Spacer(1, 0.2 * cm),
        paragraph(
            "Le theme choisi couvre l'architecture Oracle, les sauvegardes et restaurations RMAN, "
            "la gestion des tablespaces, des datafiles et du stockage ASM. Le systeme utilise LangGraph "
            "pour organiser le raisonnement sous forme de graphe avec etat, outils, memoire et evaluation.",
            body,
        ),
        Spacer(1, 0.3 * cm),
        paragraph("2. Construction de la base documentaire", heading),
        paragraph(
            "La base documentaire est construite a partir de trois fichiers PDF places dans le dossier "
            "data/documents. Ces documents sont lus page par page, puis decoupes en petits morceaux de texte "
            "afin de faciliter la recherche d'information.",
            body,
        ),
    ]

    docs_table = Table(
        [
            ["Document", "Role dans le projet"],
            ["oracle_architecture_and_administration.pdf", "Architecture Oracle, instance, SGA, PGA et processus"],
            ["backup_and_recovery_strategies.pdf", "RMAN, sauvegarde, restauration et recovery"],
            ["tablespaces_datafiles_asm_management.pdf", "Tablespaces, datafiles, autoextend et ASM"],
        ],
        colWidths=[7.2 * cm, 8.2 * cm],
    )
    docs_table.setStyle(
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
    story.extend([Spacer(1, 0.2 * cm), docs_table, Spacer(1, 0.3 * cm)])

    story.extend(
        [
            paragraph("3. Developpement de la couche LLM", heading),
            paragraph(
                "Le projet contient une couche LLM flexible. Si une cle Gemini est disponible, le systeme "
                "utilise Gemini. Si une cle OpenAI est disponible, il peut utiliser OpenAI. Si aucune cle "
                "n'est configuree ou si le service externe est indisponible, le systeme bascule vers un "
                "mode local de secours afin que l'application reste testable.",
                body,
            ),
            Spacer(1, 0.2 * cm),
            paragraph(
                "Les reponses sont adaptees au type de question : les questions simples produisent des "
                "reponses courtes et directes, tandis que les questions complexes produisent des explications "
                "plus longues avec des etapes DBA.",
                body,
            ),
            Spacer(1, 0.3 * cm),
            paragraph("4. Creation des outils", heading),
            paragraph(
                "Deux outils principaux ont ete crees. Le premier est OracleDBARetrievalTool, qui recherche "
                "les passages pertinents dans les documents PDF. Le second est un outil de checklist DBA, "
                "qui ajoute des indications operationnelles selon le sujet detecte : RMAN, ASM, tablespaces, "
                "datafiles, instance Oracle ou memoire.",
                body,
            ),
            Spacer(1, 0.3 * cm),
            paragraph("5. Architecture du graphe LangGraph", heading),
            paragraph(
                "L'architecture repose sur un graphe LangGraph construit avec StateGraph. Le state conserve "
                "la question, la requete de recherche, les documents recuperes, le score de pertinence, "
                "les notes d'outils, la trace d'execution, les temps de reponse et une petite memoire.",
                body,
            ),
        ]
    )

    graph_table = Table(
        [
            ["Noeud", "Fonction"],
            ["planner", "Prepare le plan de recherche et active les outils de diagnostic DBA"],
            ["retrieve", "Recupere les passages pertinents depuis les PDF"],
            ["grade_relevance", "Calcule si les documents recuperes sont suffisamment pertinents"],
            ["rewrite_query", "Reformule la question si la pertinence est faible"],
            ["answer", "Genere la reponse finale a partir du contexte recupere"],
            ["memory_update", "Ajoute l'echange dans la memoire du graphe"],
        ],
        colWidths=[4.6 * cm, 10.8 * cm],
    )
    graph_table.setStyle(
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
    story.extend([Spacer(1, 0.2 * cm), graph_table, Spacer(1, 0.3 * cm)])

    story.extend(
        [
            paragraph("6. Visualisation du graphe", heading),
            paragraph(
                "La visualisation du graphe est exportee au format Mermaid dans le fichier reports/graph.mmd. "
                "Cette visualisation permet de montrer clairement le parcours de l'agent : planification, "
                "recuperation documentaire, evaluation de pertinence, reformulation eventuelle, generation "
                "de la reponse et mise a jour de la memoire.",
                body,
            ),
            Spacer(1, 0.3 * cm),
            paragraph("7. Evaluation du systeme", heading),
            paragraph(
                "L'evaluation porte sur 20 questions : 10 questions simples et 10 questions complexes. "
                "Pour chaque question, le systeme sauvegarde la reponse, le temps de reponse, le score de "
                "pertinence, les documents recuperes et la trace du graphe.",
                body,
            ),
        ]
    )

    summary_table = Table(
        [
            ["Metrique", "Valeur"],
            ["Nombre total de questions", str(len(rows))],
            ["Questions simples", str(len(simple_rows))],
            ["Questions complexes", str(len(complex_rows))],
            ["Temps moyen de reponse", f"{avg(response_times):.3f} secondes"],
            ["Score moyen de pertinence", f"{avg(relevance_scores):.3f}"],
        ],
        colWidths=[7.2 * cm, 8.2 * cm],
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#b91c1c")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#fff5f5")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ]
        )
    )
    story.extend([Spacer(1, 0.2 * cm), summary_table, Spacer(1, 0.3 * cm)])

    story.extend(
        [
            paragraph("8. Analyse de la qualite des reponses", heading),
            paragraph(
                "Les questions simples doivent recevoir des reponses courtes, precises et directement "
                "liees a la notion demandee. Par exemple, une question comme 'What is an RMAN Backup Set?' "
                "doit produire une definition directe, sans recopier de longs passages des documents.",
                body,
            ),
            Spacer(1, 0.2 * cm),
            paragraph(
                "Les questions complexes demandent plus de detail. Le systeme doit expliquer les mecanismes, "
                "les impacts DBA et les etapes a suivre. Les resultats montrent que les questions complexes "
                "beneficient des mots-cles techniques comme RMAN, ASM, checkpoint, tablespace, datafile, "
                "SGA, PGA et recovery.",
                body,
            ),
            Spacer(1, 0.2 * cm),
            paragraph(
                "La pertinence des documents recuperes est analysee a partir des scores et des pages sources "
                "enregistres dans les fichiers CSV et JSON. Cela permet de verifier si la reponse repose bien "
                "sur les documents de cours.",
                body,
            ),
            PageBreak(),
            paragraph("9. Exemples de questions evaluees", heading),
        ]
    )

    example_rows = rows[:5] + rows[-5:] if len(rows) > 10 else rows
    example_data = [["ID", "Type", "Question", "Reponse courte"]]
    for row in example_rows:
        example_data.append(
            [
                row.get("id", ""),
                row.get("type", ""),
                row.get("question", ""),
                short_answer(row.get("answer", "")),
            ]
        )
    examples = Table(example_data, colWidths=[1.4 * cm, 2 * cm, 5.3 * cm, 6.7 * cm], repeatRows=1)
    examples.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#b91c1c")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#fff5f5")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ]
        )
    )
    story.extend([examples, Spacer(1, 0.3 * cm)])

    story.extend(
        [
            paragraph("10. Livrables generes", heading),
            paragraph(
                "Les principaux livrables sont : l'application Streamlit, le code source Python, "
                "les documents PDF de la base documentaire, le graphe Mermaid, les resultats d'evaluation "
                "en CSV et JSON, le rapport PDF et la simulation video au format GIF.",
                body,
            ),
            Spacer(1, 0.3 * cm),
            paragraph("11. Limites et ameliorations possibles", heading),
            paragraph(
                "La recherche actuelle utilise une approche TF-IDF locale. Elle est simple, rapide et "
                "facile a demontrer, mais elle reste moins puissante qu'une recherche semantique avec "
                "embeddings. Une amelioration possible serait d'ajouter un vrai vector store semantique, "
                "un reranker et une evaluation plus avancee de la qualite des reponses.",
                body,
            ),
            Spacer(1, 0.3 * cm),
            paragraph("12. Conclusion", heading),
            paragraph(
                "Le projet respecte les etapes demandees : construction de la base documentaire, "
                "developpement de la couche LLM, creation d'outils, architecture LangGraph avec state "
                "et memoire, visualisation du graphe, evaluation sur 10 questions simples et 10 questions "
                "complexes, puis analyse de la qualite des reponses.",
                body,
            ),
        ]
    )

    doc.build(story)
    print(f"Rapport francais genere : {OUTPUT}")


if __name__ == "__main__":
    build_report()
