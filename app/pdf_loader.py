from pathlib import Path

from pypdf import PdfReader


def save_pdf_as_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))

    text_parts = []

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)

    extracted_text = "\n\n".join(text_parts)

    if not extracted_text.strip():
        raise ValueError("The PDF contains no extractable text")

    txt_filename = pdf_path.stem + ".txt"
    txt_path = pdf_path.with_name(txt_filename)

    txt_path.write_text(extracted_text, encoding="utf-8")

    return txt_path.name
