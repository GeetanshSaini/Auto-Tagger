"""Evaluate the same method on Reuters-21578 (real multi-label news, standard ModApte split).

    python -m training.benchmark_reuters
"""
import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from sklearn.metrics import f1_score, precision_score, recall_score

from tagger.classifier import CategoryClassifier

URL = "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/reuters.zip"
CACHE = Path(__file__).resolve().parent.parent / "data" / "reuters.zip"


def load():
    if not CACHE.exists():
        print("Downloading Reuters-21578 ...")
        urllib.request.urlretrieve(URL, CACHE)
    with zipfile.ZipFile(CACHE) as z:
        cats = dict(line.split(" ", 1) for line in z.read("reuters/cats.txt").decode().splitlines())
        split = {"training": ([], []), "test": ([], [])}
        for doc_id, labels in cats.items():
            text = z.read(f"reuters/{doc_id}").decode("latin-1")
            part = split[doc_id.split("/")[0]]
            part[0].append(text)
            part[1].append(labels.split())
    return split


def main():
    split = load()
    x_tr, y_tr = split["training"]
    x_te, y_te = split["test"]
    print(f"train={len(x_tr)} test={len(x_te)}")
    clf = CategoryClassifier(min_df=3).fit(x_tr, y_tr, folds=3)
    true = clf.mlb.transform(y_te)
    probs = clf.predict_proba(x_te)
    for name, pred in (("fixed 0.5 threshold", probs >= 0.5), ("per-class thresholds", probs >= clf.thresholds)):
        print(f"{name:22s} precision={precision_score(true, pred, average='micro', zero_division=0):.3f} "
              f"recall={recall_score(true, pred, average='micro', zero_division=0):.3f} "
              f"microF1={f1_score(true, pred, average='micro', zero_division=0):.3f} "
              f"macroF1={f1_score(true, pred, average='macro', zero_division=0):.3f}")
    print(f"categories={len(clf.classes)}")


if __name__ == "__main__":
    main()
