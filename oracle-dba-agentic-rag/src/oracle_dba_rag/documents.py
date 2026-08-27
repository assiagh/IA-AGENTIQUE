from __future__ import annotations

import re
from pathlib import Path

import pdfplumber

from .schema import Document


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9_#$À-ÿ]+", text.lower())


def clean_pdf_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = text.replace("\ufffd", "-")
    text = text.replace("•", "-")
    text = text.replace("’", "'")
    text = text.replace("“", '"').replace("”", '"')
    text = text.replace("–", "-").replace("—", "-")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_pdf_documents(data_dir: Path) -> list[Document]:
    documents: list[Document] = []
    for path in sorted(data_dir.glob("*.pdf")):
        title = path.stem.replace("_", " ").title()
        with pdfplumber.open(path) as pdf:
            for page_number, page in enumerate(pdf.pages, 1):
                text = clean_pdf_text(page.extract_text(x_tolerance=1, y_tolerance=3) or "")
                if not text:
                    continue
                documents.append(
                    Document(
                        doc_id=f"{path.stem}:p{page_number}",
                        title=f"{title} - page {page_number}",
                        source=str(path),
                        text=text,
                        metadata={"filename": path.name, "page": page_number, "document": title},
                    )
                )
    return documents


def chunk_documents(documents: list[Document], chunk_size: int = 260, overlap: int = 45) -> list[Document]:
    chunks: list[Document] = []
    for document in documents:
        words = document.text.split()
        if len(words) <= chunk_size:
            chunks.append(document)
            continue
        start = 0
        chunk_index = 1
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunks.append(
                Document(
                    doc_id=f"{document.doc_id}:c{chunk_index}",
                    title=f"{document.title} - chunk {chunk_index}",
                    source=document.source,
                    text=" ".join(words[start:end]),
                    metadata={**document.metadata, "chunk": chunk_index},
                )
            )
            if end >= len(words):
                break
            start = max(0, end - overlap)
            chunk_index += 1
    return chunks
