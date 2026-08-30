from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from app.pdf_loader import save_pdf_as_text


@patch("app.pdf_loader.PdfReader")
def test_pdf_text_is_saved_next_to_upload(pdf_reader, tmp_path):
    pdf_reader.return_value.pages = [Mock(extract_text=lambda: "Page text")]
    pdf_path = tmp_path / "document.pdf"

    result = save_pdf_as_text(pdf_path)

    assert result == "document.txt"
    assert (tmp_path / result).read_text(encoding="utf-8") == "Page text"


@patch("app.pdf_loader.PdfReader")
def test_image_only_pdf_is_rejected(pdf_reader, tmp_path):
    pdf_reader.return_value.pages = [Mock(extract_text=lambda: None)]

    with pytest.raises(ValueError, match="no extractable text"):
        save_pdf_as_text(Path(tmp_path / "scan.pdf"))
