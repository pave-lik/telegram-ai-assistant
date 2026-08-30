from app import rag


def test_add_note_sanitizes_path_and_writes_to_uploads(tmp_path, monkeypatch):
    uploads = tmp_path / "uploads"
    monkeypatch.setattr(rag, "UPLOADS_DIR", uploads)

    saved_name = rag.add_note("../my note", "content")

    assert saved_name == "my_note.txt"
    assert (uploads / saved_name).read_text(encoding="utf-8") == "content"


def test_keyword_search_uses_knowledge_files(tmp_path, monkeypatch):
    (tmp_path / "python.txt").write_text("Python backend", encoding="utf-8")
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    monkeypatch.setattr(rag, "KNOWLEDGE_DIR", tmp_path)
    monkeypatch.setattr(rag, "UPLOADS_DIR", uploads)

    results = rag.search_knowledge("python")

    assert results[0]["source"] == "python.txt"
