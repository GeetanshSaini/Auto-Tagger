"""Combine the three tiers and normalise everything through the taxonomy."""
from pathlib import Path

import joblib

from . import keyphrases, ner, preprocess, seo
from .taxonomy import Taxonomy

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "classifier.joblib"
MAX_CHARS = 100_000


class Tagger:
    def __init__(self, model_path=MODEL_PATH):
        if not Path(model_path).exists():  # first run (e.g. fresh cloud deploy): train from CSV
            from training.train import train
            train(out=model_path)
        # joblib can execute code: only load model files that you created yourself
        self.classifier = joblib.load(model_path)
        tfidf = self.classifier.model.named_steps["tfidf"]
        self.idf = dict(zip(tfidf.get_feature_names_out(), tfidf.idf_))
        self.taxonomy = Taxonomy()

    def tag(self, content: str, title: str = "", top_n: int = 8):
        if len(content) > MAX_CHARS:
            raise ValueError(f"content is longer than {MAX_CHARS} characters")
        doc = preprocess.parse(content, title)
        if not doc.text.strip():
            raise ValueError("no readable text found")

        categories = self.classifier.predict(doc.weighted_text)
        for c in categories:
            if c["name"] in self.taxonomy.parent:
                c["path"] = " > ".join(self.taxonomy.path(c["name"]))
        category_names = {c["name"] for c in categories}

        micro = {}

        def add(name, score, source):
            if name not in category_names and name.lower() not in {k.lower() for k in micro}:
                micro[name] = {"name": name, "score": round(score, 3), "source": source}

        known = self.taxonomy.find(doc.weighted_text)
        for name, count in sorted(known.items(), key=lambda kv: -kv[1]):
            add(name, min(1.0, 0.6 + 0.05 * count), "taxonomy")
        for kp in keyphrases.extract(doc, self.idf, top_n=top_n * 2):
            canon = self.taxonomy.canonical(kp["name"])
            # skip phrases that only repeat a known tag, e.g. "docker containers" when Docker is listed
            if not canon and any(f" {k.lower()} " in f" {kp['name']} " for k in known):
                continue
            add(canon or kp["name"], kp["score"], "keyphrase")

        found = [e for e in ner.entities(doc.text) if not self.taxonomy.canonical(e["name"])]
        tags = sorted(micro.values(), key=lambda t: (t["source"] != "taxonomy", -t["score"]))[:top_n]
        flat = [c["name"] for c in categories] + [t["name"] for t in tags]
        return {
            "categories": categories,
            "tags": tags,
            "entities": found,
            "json_ld": seo.json_ld(doc.title or doc.text[:70], flat),
        }
