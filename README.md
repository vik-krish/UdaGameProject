1. **Primary (Local RAG)**: semantic search over an internal dataset of games stored in **ChromaDB**.
2. **Secondary (Web fallback)**: when local evidence is missing/low-confidence, call **Tavily** web search.
3. **Long-term memory**: parse new facts from web results, persist them to `memory.json`, and upsert into ChromaDB.
4. **Reporting**: return a structured answer with confidence, citations, and a trace of the agent state machine.

## Project structure

```
udaplay_project/
  data/games/                 # sample JSON game files
  udaplay/
    rag/                      # Chroma vector store + ingestion + retrieval
    agent/                    # tools + state machine
    memory/                   # persistent long-term memory store
    report/                   # structured report builder
  scripts/
    ingest.py                 # ingest JSON games -> ChromaDB
    ask.py                    # CLI question answering
  config.env.example          # copy to config.env and add keys
  requirements.txt
```

## Setup

1) Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

2) Install dependencies

```bash
pip install -r requirements.txt
```

3) Configure keys

Create `config.env` from the example and set your keys:

edit `config.env`:

```env
OPENAI_API_KEY="your_openai_key"
TAVILY_API_KEY="your_tavily_key"
```

> **Security note**: do **not** commit API keys. `config.env` is gitignored.

4) Ingest the sample dataset into ChromaDB

```bash
python scripts/ingest.py
```

5) Ask questions

```bash
python scripts/ask.py "Who developed FIFA 21?"
python scripts/ask.py "What platform was Pokémon Red launched on?"
python scripts/ask.py "What is Rockstar Games working on right now?"
```



