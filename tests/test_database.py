from app import database


def test_messages_are_returned_in_chronological_order(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "assistant.db")

    database.init_db()
    database.save_message(7, "user", "first")
    database.save_message(7, "assistant", "second")
    database.save_message(8, "user", "another user")

    messages = database.get_last_messages(7, limit=2)

    assert [(role, content) for role, content, _ in messages] == [
        ("user", "first"),
        ("assistant", "second"),
    ]
