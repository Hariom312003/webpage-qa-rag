from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from rag_pipeline import LLMUnavailable, generate_answer, page_id, prepare_documents
from vector_store import save_documents

app = FastAPI()

# Only browser extensions may call this from the browser. Without this limit,
# any website you visit could read answers about the page you scanned.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"chrome-extension://[a-p]{32}",
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ScanRequest(BaseModel):
    text: str

class AskRequest(BaseModel):
    question: str

@app.get("/")
def root():
    return {"status": "Backend running"}

@app.post("/scan")
def scan_page(data: ScanRequest):
    documents = prepare_documents(data.text)
    saved = save_documents(documents, page_id(data.text))
    if not saved:
        return {"status": "failed"}
    return {"status": "success"}

@app.post("/ask")
def ask_question(data: AskRequest):
    try:
        answer = generate_answer(data.question)
    except LLMUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    return {"answer": answer}

