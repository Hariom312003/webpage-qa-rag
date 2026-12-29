# Webpage Q&A with a Local LLM

Ask questions about the page you are reading. A Chrome extension sends the page text to a FastAPI server on your machine, which finds the relevant parts and answers with LLaMA 3 running in Ollama. No paid API and no cloud model.

> This is the first version. A newer one with hybrid search, source snippets and tests is [webpage-qa-rag-assistant](https://github.com/Hariom312003/webpage-qa-rag-assistant), which uses the Gemini API.

## How it works

```mermaid
flowchart LR
    P[Web page] --> E[Chrome extension]
    E -->|POST /scan| S[Split into chunks]
    S --> M[MiniLM embeddings]
    M --> V[(ChromaDB)]
    E -->|POST /ask| R[Retrieve 3 chunks]
    V --> R
    R --> L[LLaMA 3 via Ollama]
    L --> E
```

Text is split into 500-character chunks with 50 characters of overlap and embedded with `all-MiniLM-L6-v2`.

## Tech stack

Python, FastAPI, LangChain, ChromaDB, Sentence-Transformers, Ollama (LLaMA 3), Chrome Extension Manifest V3.

## Setup

You need Python 3.11 or newer, Chrome and [Ollama](https://ollama.com/download).

**1. Model**

```bash
ollama pull llama3
ollama serve                     # skip if Ollama already runs as a service
```

**2. Backend**

```bash
git clone https://github.com/Hariom312003/webpage-qa-rag.git
cd webpage-qa-rag/backend

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

uvicorn app:app --port 8001
```

The embedding model is downloaded on first start.

**3. Extension**

1. Open `chrome://extensions` and turn on **Developer mode**.
2. Choose **Load unpacked** and select `chrome-extension/`.
3. Open a page, click the extension, choose **Scan Page**, then ask a question.

## API

| Method and path | Body | Purpose |
| --- | --- | --- |
| `GET /` | | Status |
| `POST /scan` | `{"text": "..."}` | Chunk and store page text |
| `POST /ask` | `{"question": "..."}` | Answer from stored text |

## Limitations

- Answers use only the last page you scanned. Earlier scans stay on disk in `backend/chroma_db/`; delete that folder to clear them.
- If Ollama is not running or the model is missing, `/ask` returns an error that says what to do.
- Websites cannot call the server from your browser, but extensions can and there is no authentication. Run it locally only.
- There are no automated tests.

## Licence

[MIT](LICENSE)

**Author:** [Hariom Gupta](https://github.com/Hariom312003)
