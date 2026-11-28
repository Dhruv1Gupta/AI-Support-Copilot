"""One function the UI calls: question in -> answer, sources, confidence, log id."""
import time
from . import config, llm
from .retriever import Retriever

FALLBACK = ("I couldn't find a reliable answer to that in our knowledge base. "
            "You can raise a support ticket below and our team will get back to you.")


def answer_question(db, retriever: Retriever, session_id: str, question: str, history: list[dict],
                    provider: str | None = None):
    t0 = time.time()
    # short follow-ups ("and for enterprise?") borrow the previous user question for retrieval
    search_q = question
    if len(question.split()) <= 3:
        prev = [m["content"] for m in history if m["role"] == "user"]
        if prev:
            search_q = f"{prev[-1]} {question}"
    rows = retriever.search(search_q, config.TOP_K)
    confident = bool(rows) and rows[0]["confidence"] >= config.MIN_CONFIDENCE
    if confident:
        text, used = llm.generate(question, rows, history, provider)
    else:
        text, used, rows = FALLBACK, "none", rows[:1]
    ms = (time.time() - t0) * 1000
    conf = rows[0]["confidence"] if rows else 0.0
    log_id = db.log_chat(session_id, question, text, rows[0]["id"] if (rows and confident) else None,
                         conf, confident, used, ms)
    return {"answer": text, "sources": rows if confident else [], "confidence": conf,
            "answered": confident, "log_id": log_id, "provider": used}
