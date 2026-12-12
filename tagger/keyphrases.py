"""Tier 2: unsupervised keyphrases with Maximal Marginal Relevance (MMR).

Default scoring is statistical (weighted frequency x rarity) and needs no download.
Set USE_EMBEDDINGS=1 (and install sentence-transformers) for KeyBERT-style semantic scoring.
"""
import math
import os
import re
from collections import Counter
from functools import lru_cache

from .ner import noun_vocab
from .preprocess import STOPWORDS, Document

WORD = re.compile(r"[A-Za-z][A-Za-z0-9+#./-]*[A-Za-z0-9+#]|[A-Za-z]")


def candidates(text: str, max_n: int = 3):
    for chunk in re.split(r"[\n.!?;:,()\[\]\"]+(?:\s|$)|\n", text):
        words = WORD.findall(chunk)
        for n in range(1, max_n + 1):
            for i in range(len(words) - n + 1):
                gram = words[i:i + n]
                low = [w.lower() for w in gram]
                if any(w in STOPWORDS or len(w) < 2 for w in low):
                    continue
                yield " ".join(low)


@lru_cache(maxsize=1)
def _embedder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2"))


def extract(doc: Document, idf: dict | None = None, top_n: int = 8, lam: float = 0.7):
    nouns, allowed = noun_vocab(doc.text)  # tags should be noun phrases, not "booked cheap"
    counts = Counter(p for p in candidates(doc.weighted_text)
                     if p.split()[-1] in nouns and set(p.split()) <= allowed)
    if not counts:
        return []
    idf = idf or {}
    default_idf = max(idf.values(), default=1.0)

    def stat(phrase):
        words = phrase.split()
        rarity = sum(idf.get(w, default_idf) for w in words) / len(words)
        length_bonus = {1: 1.0, 2: 1.25, 3: 1.1}[len(words)]  # prefer "index funds" over "index"
        return (1 + math.log(counts[phrase])) * rarity * length_bonus

    pool = sorted(counts, key=lambda p: (-stat(p), p))[:60]
    top = stat(pool[0])
    rel = {p: stat(p) / top for p in pool}
    sim = lambda a, b: len(set(a.split()) & set(b.split())) / len(set(a.split()) | set(b.split()))

    if os.getenv("USE_EMBEDDINGS") == "1":
        vec = _embedder().encode([doc.text] + pool, normalize_embeddings=True)
        rel = {p: float(vec[i + 1] @ vec[0]) for i, p in enumerate(pool)}
        index = {p: i + 1 for i, p in enumerate(pool)}
        sim = lambda a, b: float(vec[index[a]] @ vec[index[b]])

    chosen = []
    while pool and len(chosen) < top_n:
        best = max(pool, key=lambda p: lam * rel[p] - (1 - lam) * max((sim(p, c) for c in chosen), default=0))
        pool.remove(best)
        # drop near-duplicates such as "docker" vs "docker containers"
        if not any(set(best.split()) <= set(c.split()) or set(c.split()) <= set(best.split()) for c in chosen):
            chosen.append(best)
    return [{"name": p, "score": round(rel[p], 3)} for p in chosen]
