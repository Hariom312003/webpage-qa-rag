import hashlib

import httpx
import ollama
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from vector_store import retrieve_documents
from langchain_ollama import OllamaLLM

MODEL = "llama3"

class LLMUnavailable(Exception):
    """Ollama is not running or cannot serve the model."""

def page_id(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

def prepare_documents(text: str):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_text(text)

    documents = [
        Document(page_content=chunk) for chunk in chunks
    ]

    return documents

def generate_answer(question: str):
    docs = retrieve_documents(question, k=3)

    if not docs:
        return "No relevant information found. Please scan the page first."

    context = "\n\n".join([doc.page_content for doc in docs])

    llm = OllamaLLM(model=MODEL)

    prompt = f"""
You are an assistant that answers strictly using the given context.

Context:
{context}

Question:
{question}

Answer:
"""

    try:
        return llm.invoke(prompt)
    except (httpx.ConnectError, ConnectionError) as exc:
        raise LLMUnavailable(
            "Ollama is not running. Start it with `ollama serve`, then ask again."
        ) from exc
    except ollama.ResponseError as exc:
        raise LLMUnavailable(
            f"Ollama error: {exc.error}. If the model is missing, run `ollama pull {MODEL}`."
        ) from exc
