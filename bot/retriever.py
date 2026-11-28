"""TF-IDF retriever (free, no model download) with a keyword-phrase boost."""
import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

# keep question words out of the way, but keep meaningful ones like "api", "2fa"
_STOP = list(ENGLISH_STOP_WORDS - {"api"}) + ["please", "tell", "know", "want", "need", "can", "does", "do"]


_TOKEN = re.compile(r"[\w\-]+")


def _stem(w: str) -> str:
    for suf in ("ies", "es", "s", "ing", "ed"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def _tokens(text: str) -> list[str]:
    return [_stem(t) for t in _TOKEN.findall(text.lower()) if t not in _STOP and len(t) > 1]


def _analyzer(text: str) -> list[str]:
    toks = _tokens(text)
    return toks + [f"{a} {b}" for a, b in zip(toks, toks[1:])]


def _doc(r) -> str:
    # topic and keywords are repeated so they weigh more than the body text
    return f"{r['topic']} {r['topic']} {r['topic']} {r.get('keywords') or ''} {r.get('keywords') or ''} {r['content_text']}"


class Retriever:
    def __init__(self, kb: pd.DataFrame):
        self.kb = kb.reset_index(drop=True)
        self.ready = not self.kb.empty
        if not self.ready:
            return
        docs = [_doc(r) for _, r in self.kb.iterrows()]
        self.vec = TfidfVectorizer(analyzer=_analyzer, sublinear_tf=True)
        self.matrix = self.vec.fit_transform(docs)
        self.vocab = [set(_tokens(d)) for d in docs]
        self.kw = [
            [k.strip().lower() for k in str(v or "").split(",") if k.strip()]
            for v in self.kb["keywords"]
        ]

    def search(self, question: str, top_k: int = 3) -> list[dict]:
        if not self.ready or not question.strip():
            return []
        q = question.lower()
        sims = cosine_similarity(self.vec.transform([q]), self.matrix)[0]
        for i, kws in enumerate(self.kw):  # exact keyword/phrase hit bonus
            hits = sum(1 for k in kws if re.search(rf"(?<!\w){re.escape(k)}(?!\w)", q))
            sims[i] += min(0.12 * hits, 0.3)
        qt = set(_tokens(q))
        for i, v in enumerate(self.vocab):  # coverage: how many question words does this entry know?
            cov = len(qt & v) / len(qt) if qt else 0
            if cov < 0.5:
                sims[i] *= 0.5
        order = np.argsort(-sims)[:top_k]
        out = []
        for i in order:
            if sims[i] <= 0:
                continue
            row = self.kb.iloc[i].to_dict()
            row["confidence"] = float(min(sims[i], 1.0))
            out.append(row)
        return out
