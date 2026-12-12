"""Tier 3: named entities with spaCy."""
import os
from functools import lru_cache

LABELS = {"PERSON", "ORG", "PRODUCT", "GPE"}


@lru_cache(maxsize=1)
def _nlp():
    import spacy
    return spacy.load(os.getenv("SPACY_MODEL", "en_core_web_sm"), disable=["lemmatizer"])


def noun_vocab(text: str):
    """Words used as nouns, and words usable inside a noun phrase (nouns + adjectives)."""
    nouns, modifiers = set(), set()
    for tok in _nlp()(text[:100_000]):
        if tok.pos_ in ("NOUN", "PROPN"):
            nouns.add(tok.lower_)
        elif tok.pos_ == "ADJ":
            modifiers.add(tok.lower_)
    return nouns, nouns | modifiers


def entities(text: str, limit: int = 15):
    seen = {}
    for ent in _nlp()(text[:100_000]).ents:
        name = " ".join(ent.text.split()).strip(".,:;'\"")
        if ent.label_ in LABELS and len(name) > 1:
            item = seen.setdefault(name.lower(), {"name": name, "type": ent.label_, "count": 0})
            item["count"] += 1
    return sorted(seen.values(), key=lambda e: -e["count"])[:limit]
