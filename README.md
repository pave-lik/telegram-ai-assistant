# Orbit Assistant AI

A Telegram assistant that combines conversation history, a local Ollama model, and retrieval-augmented generation (RAG). Users can ask questions against a local text knowledge base, add notes, upload text-based PDFs, and rebuild a persistent ChromaDB index from Telegram.

The project is intentionally local-first: the language model runs through Ollama, messages are stored in SQLite, and embeddings are persisted in ChromaDB.

## Implemented features

- Telegram bot built with aiogram 3
- Local LLM responses through Ollama (`llama3.1:8b` by default)
- Per-user conversation history in SQLite
- RAG over `.txt` knowledge documents
- Semantic search with Sentence Transformers and ChromaDB
- PDF text extraction with pypdf
- PDF uploads and custom notes from Telegram
- Automatic vector-index rebuild after an upload or note
- Manual source listing and reindexing commands
- Docker Compose setup and GitHub Actions checks

## Architecture

```text
Telegram user
    |
    v
aiogram handlers ---------> SQLite conversation history
    |
    +----> PDF/text ingestion ----> knowledge/*.txt
    |                                  |
    |                                  v
    +----> semantic query --------> ChromaDB
    |                                  |
    +<--------- retrieved context <----+
    |
    v
Ollama chat API (local LLM)
    |
    v
Telegram response
```

The current index stores one embedding per text file. This is suitable for the small sample knowledge base included here; chunking larger documents is listed as a future improvement rather than presented as an existing capability.

## Technology

- Python 3.12
- aiogram, Ollama Python client
- SQLite
- ChromaDB and `sentence-transformers/all-MiniLM-L6-v2`
- pypdf
- pytest, Ruff, GitHub Actions
- Docker and Docker Compose

## Project structure

```text
app/
├── config.py          # environment and filesystem configuration
├── database.py        # SQLite message persistence
├── llm.py             # Ollama chat call
├── main.py            # Telegram handlers and polling entry point
├── pdf_loader.py      # PDF text extraction
├── rag.py             # text sources, notes, and keyword fallback utilities
└── vector_store.py    # embeddings, ChromaDB indexing, semantic retrieval
knowledge/             # versioned sample text documents
tests/                 # unit tests for persistence and ingestion
.github/workflows/     # CI configuration
```

Runtime uploads, the SQLite database, ChromaDB files, `.env`, caches, and PDFs are ignored by Git.

## Prerequisites

- Python 3.12
- A Telegram bot token created with [BotFather](https://t.me/BotFather)
- [Ollama](https://ollama.com/) installed and running

## Local setup

1. Create and activate a virtual environment:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Create the local configuration:

   ```bash
   cp .env.example .env
   ```

   Set `BOT_TOKEN` in `.env`. Do not commit this file.

4. Start Ollama and download the configured model:

   ```bash
   ollama serve
   ollama pull llama3.1:8b
   ```

   If Ollama already runs as a service, only the `pull` command is needed. To use a different installed model, set `OLLAMA_MODEL` in `.env`.

5. Start the bot:

   ```bash
   python -m app.main
   ```

The first semantic-search or indexing operation downloads the `all-MiniLM-L6-v2` embedding model. Run `/reindex` once after setup to index the versioned sample documents.

## Telegram commands and RAG workflow

| Command or action | Behaviour |
| --- | --- |
| `/start` | Introduces the assistant and initializes normal interaction |
| `/sources` | Lists text files available to the knowledge base |
| `/add_note filename content` | Saves a text note and rebuilds the vector index |
| `/reindex` | Rebuilds ChromaDB from all available text sources |
| Upload a PDF | Extracts text, saves it locally, and rebuilds the index |
| Send normal text | Retrieves semantic context and sends it with recent history to Ollama |

PDF ingestion uses text extraction, not OCR. Scanned image-only PDFs are rejected with an explanatory error. Uploaded PDFs and their extracted text live under `knowledge/uploads/` and are intentionally excluded from version control.

## Docker Compose

Prepare `.env`, make sure Ollama is running on the host, then run:

```bash
docker compose up --build
```

Compose mounts these runtime paths:

- `knowledge/` for sample documents and local uploads
- `chroma_db/` for the persistent vector index
- `data/` for the SQLite database

Inside the container, `OLLAMA_HOST` defaults to `http://host.docker.internal:11434`. Override it in the shell or `.env` when Ollama runs elsewhere. On Linux, Compose maps `host.docker.internal` to the host gateway.

Stop the service with:

```bash
docker compose down
```

The mounted runtime directories remain on disk after the container stops.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `BOT_TOKEN` | required | Telegram bot token |
| `OLLAMA_MODEL` | `llama3.1:8b` | Ollama model name |
| `OLLAMA_HOST` | Ollama client default | Ollama API URL |
| `DB_PATH` | `assistant.db` in the project root | SQLite file location |
| `KNOWLEDGE_DIR` | `knowledge/` | Text knowledge directory |
| `CHROMA_DIR` | `chroma_db/` | Persistent ChromaDB directory |

## Tests and quality checks

Install development dependencies and run the same checks as CI:

```bash
pip install -r requirements-dev.txt
ruff check app tests
ruff format --check app tests
pytest
python -m compileall -q app
```

The tests avoid Telegram, Ollama, model downloads, and production runtime data. CI runs on Python 3.12 for every push and pull request.

## Current limitations and future improvements

- Split long documents into chunks and return narrower citations instead of embedding one complete file at a time.
- Add OCR for image-only PDFs.
- Add access controls for knowledge-management commands in multi-user deployments.
- Move blocking ingestion and inference work to a dedicated job queue for larger workloads.
- Add integration tests against disposable ChromaDB and mocked Telegram updates.
- Add a web interface if a second client is needed.

## Security and data handling

- Keep Telegram tokens and other secrets only in `.env` or a secret manager.
- Treat `assistant.db`, `knowledge/uploads/`, and `chroma_db/` as private runtime data.
- The bot sends prompts to the configured Ollama server; with the default local setup, model inference does not require a hosted LLM API.
- Before publishing a fork, inspect both tracked files and Git history for secrets or personal documents.
