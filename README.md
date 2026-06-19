# Orbit Assistant AI

AI-powered Telegram assistant with long-term memory, local LLM integration and Retrieval-Augmented Generation (RAG).

## Features

* Telegram Bot Interface
* Conversation Memory (SQLite)
* Local LLM via Ollama
* Multi-document Knowledge Base
* RAG (Retrieval-Augmented Generation)
* Knowledge Source Inspection
* Add Notes via Telegram Commands
* Persistent Chat History

## Tech Stack

* Python 3.14
* aiogram
* SQLite
* Ollama
* Llama 3.1 8B
* Git

## Project Structure

```text
app/
├── config.py
├── database.py
├── llm.py
├── main.py
├── models.py
└── rag.py

knowledge/
├── fastapi_notes.txt
├── python_notes.txt
├── sql_notes.txt
└── docker_notes.txt
```

## Architecture

```text
User
  ↓
Telegram Bot
  ↓
SQLite Memory
  ↓
Knowledge Search (RAG)
  ↓
Ollama (Llama 3.1)
  ↓
AI Response
```

## Supported Commands

### Start Bot

```text
/start
```

### Show Knowledge Sources

```text
/sources
```

### Add Knowledge Note

```text
/add_note filename content
```

Example:

```text
/add_note ai_agents AI agents can use tools and memory.
```

## Knowledge Base

The assistant can search across multiple knowledge files:

* FastAPI
* Python
* SQL
* Docker
* Custom notes added through Telegram

## Example Questions

```text
What is FastAPI?
```

```text
What is SQL used for?
```

```text
What can AI agents use?
```

## Roadmap

* [x] Telegram Bot
* [x] SQLite Memory
* [x] Ollama Integration
* [x] Local LLM
* [x] Multi-document RAG
* [x] Add Notes via Telegram
* [x] Knowledge Source Listing
* [ ] TXT Upload via Telegram
* [ ] PDF Upload Support
* [ ] Semantic Search
* [ ] ChromaDB Integration
* [ ] Web Interface
* [ ] Docker Support

## Future Improvements

* PDF ingestion
* Vector database support
* Semantic search
* Agent tools
* Web UI
* Multi-user knowledge bases

```
```
