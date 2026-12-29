from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

DB_DIR = "./chroma_db"
# Remembers which page was scanned last, so answers come from that page only.
LAST_PAGE_FILE = Path(DB_DIR) / "last_page"

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

def get_vector_store(page_id: str):
    # One collection per page, so pages are never mixed in an answer.
    return Chroma(
        collection_name=f"page_{page_id}",
        persist_directory=DB_DIR,
        embedding_function=embedding_model
    )

def save_documents(documents: list[Document], page_id: str):
    if not documents:
        return False
    db = get_vector_store(page_id)
    # Stable ids: scanning the same page again overwrites instead of duplicating.
    ids = [f"{page_id}-{i}" for i in range(len(documents))]
    db.add_documents(documents, ids=ids)
    LAST_PAGE_FILE.write_text(page_id)
    return True

def retrieve_documents(query: str, k: int = 4):
    if not LAST_PAGE_FILE.exists():
        return []
    db = get_vector_store(LAST_PAGE_FILE.read_text().strip())
    return db.similarity_search(query, k=k)
