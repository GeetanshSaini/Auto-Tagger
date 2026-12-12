"""Canonical tag names, synonym resolution and the category tree."""
import re
from difflib import SequenceMatcher
from pathlib import Path

import yaml

DEFAULT = Path(__file__).resolve().parent.parent / "data" / "taxonomy.yaml"


class Taxonomy:
    def __init__(self, path=DEFAULT):
        nodes = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        self.parent = {n["name"]: n.get("parent") for n in nodes}
        self.alias = {}
        for n in nodes:
            for a in [n["name"], *n.get("synonyms", [])]:
                self.alias[a.lower()] = n["name"]
        for name in self.parent:  # fail early on a typo or a loop in the tree
            self.path(name)

    def path(self, name: str):
        chain = []
        while name:
            if name in chain or name not in self.parent:
                raise ValueError(f"bad taxonomy near '{name}'")
            chain.append(name)
            name = self.parent[name]
        return chain[::-1]

    def canonical(self, term: str, cutoff: float = 0.9):
        """Exact synonym match first, then a fuzzy (edit-distance style) match."""
        t = " ".join(term.lower().split())
        if t in self.alias:
            return self.alias[t]
        if len(t) >= 6:
            score, key = max((SequenceMatcher(None, t, k).ratio(), k) for k in self.alias)
            if score >= cutoff:
                return self.alias[key]
        return None

    def find(self, text: str):
        """Known taxonomy terms that literally appear in the text, with counts."""
        low, found = text.lower(), {}
        for alias, name in self.alias.items():
            if self.parent[name] is None:
                continue
            n = len(re.findall(rf"(?<![\w-]){re.escape(alias)}(?![\w-])", low))
            if n:
                found[name] = found.get(name, 0) + n
        return found
