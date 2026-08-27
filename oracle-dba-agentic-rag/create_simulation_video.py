"""Create a short animated simulation for the project presentation."""

from __future__ import annotations

import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


REPORTS = Path("reports")
OUTPUT = REPORTS / "simulation_video.gif"
SIZE = (1280, 720)
RED = (185, 28, 28)
DARK = (31, 41, 55)
LIGHT = (255, 245, 245)
WHITE = (255, 255, 255)
GREY = (107, 114, 128)


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    names = ["arialbd.ttf" if bold else "arial.ttf", "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


TITLE = font(44, bold=True)
SUBTITLE = font(28, bold=True)
BODY = font(25)
SMALL = font(21)
CODE = font(23)


def wrap(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        if sum(len(item) + 1 for item in current) + len(word) > max_chars:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines


def draw_text(draw: ImageDraw.ImageDraw, lines: list[str], xy: tuple[int, int], fill=DARK, line_gap=12, text_font=BODY) -> None:
    x, y = xy
    for line in lines:
        draw.text((x, y), line, fill=fill, font=text_font)
        y += text_font.size + line_gap


def read_stats() -> tuple[int, float, float]:
    path = REPORTS / "evaluation_results.csv"
    if not path.exists():
        return 20, 0.0, 0.0
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    times = [float(row.get("response_time_seconds") or 0) for row in rows]
    scores = [float(row.get("relevance_score") or 0) for row in rows]
    return (
        len(rows),
        sum(times) / len(times) if times else 0.0,
        sum(scores) / len(scores) if scores else 0.0,
    )


def base_slide(title: str, subtitle: str | None = None) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", SIZE, WHITE)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1280, 88), fill=RED)
    draw.text((55, 22), "Oracle DBA Agentic RAG", fill=WHITE, font=SUBTITLE)
    draw.text((55, 125), title, fill=RED, font=TITLE)
    if subtitle:
        draw.text((58, 185), subtitle, fill=GREY, font=SMALL)
    return image, draw


def make_slides() -> list[Image.Image]:
    count, avg_time, avg_score = read_stats()
    slides: list[Image.Image] = []

    image, draw = base_slide("Project Simulation", "Agentic RAG assistant for Oracle Database Administration")
    draw.rounded_rectangle((90, 255, 1190, 570), radius=20, fill=LIGHT, outline=RED, width=4)
    draw_text(
        draw,
        [
            "Knowledge base: 3 Oracle DBA PDF documents",
            "Interface: Streamlit personalized page",
            "Workflow: LangGraph with state, tools, retrieval, memory and evaluation",
        ],
        (140, 310),
    )
    slides.append(image)

    image, draw = base_slide("1. User Question")
    draw.rounded_rectangle((90, 230, 1190, 500), radius=18, fill=(249, 250, 251), outline=(229, 231, 235), width=3)
    draw.text((140, 285), "Ask an Oracle DBA question:", fill=GREY, font=SMALL)
    draw.rounded_rectangle((140, 340, 1140, 410), radius=12, fill=WHITE, outline=RED, width=3)
    draw.text((170, 360), "What is an RMAN Backup Set?", fill=DARK, font=BODY)
    slides.append(image)

    image, draw = base_slide("2. LangGraph Workflow")
    nodes = [
        ("Planner", 110, 260),
        ("Retrieve", 330, 260),
        ("Grade", 550, 260),
        ("Answer", 770, 260),
        ("Memory", 990, 260),
    ]
    for label, x, y in nodes:
        draw.rounded_rectangle((x, y, x + 150, y + 80), radius=16, fill=LIGHT, outline=RED, width=3)
        draw.text((x + 28, y + 25), label, fill=DARK, font=SMALL)
    for _, x, y in nodes[:-1]:
        draw.line((x + 150, y + 40, x + 220, y + 40), fill=RED, width=5)
        draw.polygon([(x + 220, y + 40), (x + 205, y + 30), (x + 205, y + 50)], fill=RED)
    draw.line((625, 340, 625, 455, 330, 455, 330, 340), fill=GREY, width=4)
    draw.text((390, 475), "If relevance is weak: rewrite query and retrieve again", fill=GREY, font=SMALL)
    slides.append(image)

    image, draw = base_slide("3. Retrieved Evidence")
    draw.rounded_rectangle((90, 220, 1190, 555), radius=16, fill=(249, 250, 251), outline=(229, 231, 235), width=3)
    docs = [
        "backup_and_recovery_strategies.pdf",
        "oracle_architecture_and_administration.pdf",
        "tablespaces_datafiles_asm_management.pdf",
    ]
    y = 275
    for item in docs:
        draw.ellipse((140, y + 8, 160, y + 28), fill=RED)
        draw.text((185, y), item, fill=DARK, font=BODY)
        y += 70
    draw.text((140, 500), "The retriever returns the most relevant PDF pages and scores.", fill=GREY, font=SMALL)
    slides.append(image)

    image, draw = base_slide("4. Generated Answer")
    draw.rounded_rectangle((90, 240, 1190, 530), radius=18, fill=LIGHT, outline=RED, width=4)
    answer = "An RMAN Backup Set is a proprietary backup stream composed of physical backup pieces. It omits empty blocks and can be compressed."
    draw_text(draw, wrap(answer, 74), (140, 310), text_font=BODY)
    slides.append(image)

    image, draw = base_slide("5. Evaluation Test")
    draw.rounded_rectangle((115, 245, 1165, 540), radius=20, fill=(249, 250, 251), outline=(229, 231, 235), width=3)
    draw_text(
        draw,
        [
            f"Questions tested: {count}",
            "10 simple questions + 10 complex scenario questions",
            f"Average response time: {avg_time:.3f} seconds",
            f"Average relevance score: {avg_score:.3f}",
        ],
        (165, 295),
    )
    slides.append(image)

    image, draw = base_slide("6. Final Deliverables")
    draw_text(
        draw,
        [
            "reports/evaluation_results.csv",
            "reports/evaluation_results.json",
            "reports/graph.mmd",
            "reports/Oracle_DBA_Agentic_RAG_Report.pdf",
            "reports/simulation_video.gif",
        ],
        (140, 240),
    )
    draw.text((140, 610), "The project is ready for demonstration.", fill=RED, font=SUBTITLE)
    slides.append(image)

    return slides


def main() -> None:
    REPORTS.mkdir(exist_ok=True)
    slides = make_slides()
    frames: list[Image.Image] = []
    for slide in slides:
        frames.extend([slide] * 14)
    frames[0].save(
        OUTPUT,
        save_all=True,
        append_images=frames[1:],
        duration=150,
        loop=0,
        optimize=False,
    )
    print(f"Simulation video generated: {OUTPUT}")


if __name__ == "__main__":
    main()
