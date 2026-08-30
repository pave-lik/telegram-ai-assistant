from unittest.mock import Mock

from app import vector_store


def test_semantic_search_skips_model_for_empty_collection(monkeypatch):
    collection = Mock()
    collection.count.return_value = 0
    monkeypatch.setattr(vector_store, "get_collection", lambda: collection)
    model_factory = Mock()
    monkeypatch.setattr(vector_store, "get_model", model_factory)

    assert vector_store.semantic_search("question") == []
    model_factory.assert_not_called()


def test_semantic_search_limits_results_to_collection_size(monkeypatch):
    collection = Mock()
    collection.count.return_value = 1
    collection.query.return_value = {
        "documents": [["answer"]],
        "metadatas": [[{"source": "sample.txt"}]],
    }
    model = Mock()
    model.encode.return_value.tolist.return_value = [0.1, 0.2]
    monkeypatch.setattr(vector_store, "get_collection", lambda: collection)
    monkeypatch.setattr(vector_store, "get_model", lambda: model)

    results = vector_store.semantic_search("question", limit=3)

    assert results == [{"source": "sample.txt", "content": "answer"}]
    collection.query.assert_called_once_with(query_embeddings=[[0.1, 0.2]], n_results=1)
