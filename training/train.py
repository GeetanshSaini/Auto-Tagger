"""Train the category classifier.  CSV columns: title, content, labels (separated by ';').

    python -m training.train --data data/sample_blogs.csv
"""
import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, f1_score, hamming_loss
from sklearn.model_selection import train_test_split

from tagger.classifier import CategoryClassifier
from tagger.preprocess import parse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "sample_blogs.csv"


def load(path):
    df = pd.read_csv(path).fillna("")
    texts = [parse(r.content, r.title).weighted_text for r in df.itertuples()]
    labels = [[x.strip() for x in r.split(";") if x.strip()] for r in df.labels]
    return texts, labels


def evaluate(texts, labels):
    """Honest score: thresholds and weights never see the test posts."""
    x_tr, x_te, y_tr, y_te = train_test_split(texts, labels, test_size=0.25, random_state=42)
    clf = CategoryClassifier().fit(x_tr, y_tr)
    true = clf.mlb.transform(y_te)
    pred = (clf.predict_proba(x_te) >= clf.thresholds).astype(int)
    print(f"Test posts: {len(x_te)}")
    print(f"Micro F1: {f1_score(true, pred, average='micro', zero_division=0):.3f}")
    print(f"Macro F1: {f1_score(true, pred, average='macro', zero_division=0):.3f}")
    print(f"Hamming loss: {hamming_loss(true, pred):.3f}")
    print(classification_report(true, pred, target_names=clf.classes, zero_division=0))


def train(data=DATA, out=ROOT / "models" / "classifier.joblib", report=False):
    texts, labels = load(data)
    if report:
        evaluate(texts, labels)
    clf = CategoryClassifier().fit(texts, labels)  # final model uses all the data
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(clf, out)
    print(f"Saved model to {out} ({len(texts)} posts, {len(clf.classes)} categories)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DATA)
    train(ap.parse_args().data, report=True)
