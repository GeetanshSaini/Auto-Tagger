"""Tier 1: multi-label category classifier (TF-IDF + one-vs-rest logistic regression)."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MultiLabelBinarizer

from .preprocess import STOPWORDS


def build_model(min_df: int = 1) -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(stop_words=sorted(STOPWORDS), ngram_range=(1, 2),
                                  sublinear_tf=True, min_df=min_df)),
        ("clf", OneVsRestClassifier(LogisticRegression(alpha=0.1, class_weight="balanced", max_iter=2000))),
    ])


class CategoryClassifier:
    def __init__(self, min_df: int = 1):
        self.model = build_model(min_df)
        self.mlb = MultiLabelBinarizer()
        self.thresholds = None

    def fit(self, texts, labels, folds: int = 5):
        y = self.mlb.fit_transform(labels)
        # one threshold per class, tuned on out-of-fold predictions (never on training fit)
        cv = KFold(folds, shuffle=True, random_state=42)
        oof = cross_val_predict(self.model, texts, y, cv=cv, method="predict_proba")
        grid = np.arange(0.15, 0.81, 0.05)
        self.thresholds = np.array([
            max(grid, key=lambda t: (f1_score(y[:, i], oof[:, i] >= t, zero_division=0), -abs(t - 0.5)))
            for i in range(y.shape[1])
        ])
        self.model.fit(texts, y)
        return self

    @property
    def classes(self):
        return list(self.mlb.classes_)

    def predict_proba(self, texts):
        return self.model.predict_proba(texts)

    def predict(self, text: str):
        """Categories above their threshold. Returns [] when the model is not sure."""
        probs = self.predict_proba([text])[0]
        hits = [{"name": c, "score": round(float(p), 3)}
                for c, p, t in zip(self.classes, probs, self.thresholds) if p >= t]
        return sorted(hits, key=lambda h: -h["score"])
