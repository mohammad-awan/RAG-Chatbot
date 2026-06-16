from pathlib import Path

import pandas as pd
from pypdf import PdfReader


def extract_pdf_text(file_path: str) -> list[dict]:
    reader = PdfReader(file_path)
    items: list[dict] = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            items.append(
                {
                    "text": text.strip(),
                    "source_ref": f"page {page_number}",
                }
            )

    return items


def extract_csv_text(file_path: str) -> list[dict]:
    items: list[dict] = []

    for chunk in pd.read_csv(file_path, chunksize=500):
        chunk = chunk.fillna("")

        for index, row in chunk.iterrows():
            row_text = " | ".join(
                f"{column}: {row[column]}" for column in chunk.columns
            )

            items.append(
                {
                    "text": row_text,
                    "source_ref": f"row {index + 2}",
                }
            )

    return items


def parse_file(file_path: str, file_type: str) -> list[dict]:
    file_type = file_type.lower()

    if file_type == "pdf":
        return extract_pdf_text(file_path)

    if file_type == "csv":
        return extract_csv_text(file_path)

    suffix = Path(file_path).suffix.lower()

    if suffix == ".pdf":
        return extract_pdf_text(file_path)

    if suffix == ".csv":
        return extract_csv_text(file_path)

    raise ValueError("Unsupported file type.")