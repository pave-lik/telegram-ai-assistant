from pathlib import Path
from pypdf import PdfReader


KNOWLEDGE_DIR = Path("knowledge")


def save_pdf_as_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))

    text_parts = []

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)

    extracted_text = "\n\n".join(text_parts)

    txt_filename = pdf_path.stem + ".txt"
    txt_path = KNOWLEDGE_DIR / txt_filename

    txt_path.write_text(extracted_text, encoding="utf-8")

    return txt_path.name
