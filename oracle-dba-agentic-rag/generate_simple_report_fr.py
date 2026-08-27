"""Genere un rapport court et humain en francais."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


REPORTS = Path("reports")
OUTPUT = REPORTS / "Rapport_Simple_Oracle_DBA_Agentic_RAG_FR.pdf"


def p(text: str, style):
    return Paragraph(escape(text), style)


def read_evaluation_rows() -> list[dict[str, str]]:
    path = REPORTS / "evaluation_results.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def average(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def build_report() -> None:
    REPORTS.mkdir(exist_ok=True)
    rows = read_evaluation_rows()
    simple_count = len([row for row in rows if row.get("type") == "simple"])
    complex_count = len([row for row in rows if row.get("type") == "complex"])
    response_times = [float(row.get("response_time_seconds") or 0) for row in rows]
    relevance_scores = [float(row.get("relevance_score") or 0) for row in rows]

    styles = getSampleStyleSheet()
    title = styles["Title"]
    heading = styles["Heading2"]
    body = styles["BodyText"]
    body.leading = 15

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title="Rapport simple Oracle DBA Agentic RAG",
    )

    story = [
        p("Rapport du projet : Oracle DBA Agentic RAG", title),
        p(f"Date : {datetime.now().strftime('%d/%m/%Y')}", body),
        Spacer(1, 0.35 * cm),
        p("1. Presentation du projet", heading),
        p(
            "Dans ce projet, j'ai realise un assistant intelligent base sur l'approche Agentic RAG. "
            "Le theme choisi est l'administration des bases de donnees Oracle. L'objectif principal "
            "est de permettre a l'utilisateur de poser des questions sur Oracle DBA et d'obtenir des "
            "reponses a partir de documents de cours.",
            body,
        ),
        Spacer(1, 0.15 * cm),
        p(
            "Le projet couvre plusieurs parties importantes de l'administration Oracle, comme "
            "l'architecture de la base, les sauvegardes et restaurations avec RMAN, la gestion des "
            "tablespaces, des datafiles et du stockage ASM.",
            body,
        ),
        Spacer(1, 0.25 * cm),
        p("2. Base documentaire", heading),
        p(
            "La base documentaire est construite a partir de trois fichiers PDF. Ces documents sont "
            "places dans le dossier data/documents. Le systeme lit les pages des PDF, extrait leur "
            "contenu, puis les decoupe en petits passages afin de faciliter la recherche.",
            body,
        ),
        Spacer(1, 0.15 * cm),
        p(
            "Les documents utilises sont : oracle_architecture_and_administration.pdf, "
            "backup_and_recovery_strategies.pdf et tablespaces_datafiles_asm_management.pdf. "
            "Chaque passage garde aussi le nom du fichier et le numero de page pour savoir d'ou vient "
            "l'information.",
            body,
        ),
        Spacer(1, 0.25 * cm),
        p("3. Fonctionnement general du systeme", heading),
        p(
            "Quand l'utilisateur pose une question, le systeme ne repond pas directement. Il suit "
            "plusieurs etapes. D'abord, il analyse la question et prepare une strategie de recherche. "
            "Ensuite, il cherche les passages les plus pertinents dans les documents. Apres cela, il "
            "verifie si les documents recuperes sont assez utiles. Si les resultats ne sont pas bons, "
            "la question peut etre reformulee avec des mots-cles plus techniques.",
            body,
        ),
        Spacer(1, 0.15 * cm),
        p(
            "Enfin, le systeme genere la reponse finale en se basant sur les passages recuperes. "
            "Les questions simples donnent des reponses courtes et directes. Les questions complexes "
            "donnent des reponses plus detaillees avec une explication plus complete.",
            body,
        ),
        Spacer(1, 0.25 * cm),
        p("4. Architecture Agentic RAG", heading),
        p(
            "Pour organiser le raisonnement, j'ai utilise LangGraph. Le graphe contient plusieurs "
            "noeuds : planner, retrieve, grade_relevance, rewrite_query, answer et memory_update. "
            "Cette architecture rend le projet plus agentique, car le systeme suit un processus clair "
            "au lieu de faire une simple recherche documentaire.",
            body,
        ),
        Spacer(1, 0.15 * cm),
        p(
            "Le projet utilise aussi un state pour garder les informations importantes pendant "
            "l'execution : la question, les documents recuperes, le score de pertinence, la trace du "
            "graphe, le temps de reponse et la memoire. La visualisation du graphe est generee dans "
            "le fichier reports/graph.mmd.",
            body,
        ),
        Spacer(1, 0.25 * cm),
        p("5. Interface et outils", heading),
        p(
            "J'ai cree une interface avec Streamlit pour rendre le projet facile a tester. "
            "L'utilisateur peut ecrire une question dans la page web et recevoir la reponse dans une "
            "zone visible. L'interface est personnalisee avec le titre Oracle DBA Agentic RAG et une "
            "image utilisee comme logo dans la barre laterale.",
            body,
        ),
        Spacer(1, 0.15 * cm),
        p(
            "Le projet contient aussi des outils internes. Le premier outil sert a rechercher dans la "
            "base documentaire. Le deuxieme ajoute des indications DBA selon le type de question, par "
            "exemple RMAN, ASM, tablespace ou architecture Oracle.",
            body,
        ),
        Spacer(1, 0.25 * cm),
        p("6. Evaluation", heading),
        p(
            "Pour evaluer le systeme, j'ai utilise 20 questions : 10 questions simples et 10 questions "
            "complexes. Pour chaque question, le systeme enregistre la reponse, le temps de reponse, "
            "le score de pertinence, les documents recuperes et la trace du graphe.",
            body,
        ),
    ]

    table = Table(
        [
            ["Element", "Resultat"],
            ["Nombre total de questions", str(len(rows))],
            ["Questions simples", str(simple_count)],
            ["Questions complexes", str(complex_count)],
            ["Temps moyen de reponse", f"{average(response_times):.3f} secondes"],
            ["Score moyen de pertinence", f"{average(relevance_scores):.3f}"],
        ],
        colWidths=[7 * cm, 8 * cm],
    )
    table.setStyle(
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

    story.extend(
        [
            Spacer(1, 0.2 * cm),
            table,
            Spacer(1, 0.25 * cm),
            p("7. Analyse des resultats", heading),
            p(
                "Les resultats montrent que le systeme repond correctement aux questions simples "
                "lorsque la notion existe clairement dans les documents. Pour les questions complexes, "
                "les reponses sont plus longues et expliquent mieux les etapes d'administration. "
                "La pertinence depend surtout de la qualite des passages recuperes depuis les PDF.",
                body,
            ),
            Spacer(1, 0.15 * cm),
            p(
                "Une limite du projet est que la recherche utilise une methode locale basee sur les "
                "mots-cles. Elle est rapide et pratique pour une demonstration, mais une version plus "
                "avancee pourrait utiliser des embeddings semantiques et un meilleur reranking des "
                "documents.",
                body,
            ),
            Spacer(1, 0.25 * cm),
            p("8. Conclusion", heading),
            p(
                "Ce projet m'a permis de construire un systeme Agentic RAG complet autour d'un sujet "
                "concret : l'administration Oracle Database. Il contient une base documentaire, une "
                "couche LLM, des outils, un graphe LangGraph avec state et memoire, une interface "
                "Streamlit, une visualisation du graphe et une evaluation sur 20 questions.",
                body,
            ),
            Spacer(1, 0.15 * cm),
            p(
                "Le projet est donc pret pour la demonstration. Il montre comment un assistant RAG peut "
                "aider un DBA a retrouver rapidement des informations techniques a partir de documents "
                "de cours.",
                body,
            ),
        ]
    )

    doc.build(story)
    print(f"Rapport simple genere : {OUTPUT}")


if __name__ == "__main__":
    build_report()
