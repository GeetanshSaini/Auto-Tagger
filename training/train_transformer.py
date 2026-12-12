"""Optional upgrade: fine-tune DistilRoBERTa for the categories. Use a free GPU (Google Colab).

    pip install -r requirements-advanced.txt
    python -m training.train_transformer --data data/sample_blogs.csv

Note: the web app and API use the lightweight model. This script is for your experiments/report.
"""
import argparse

import numpy as np
import torch
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MultiLabelBinarizer
from transformers import AutoModelForSequenceClassification, AutoTokenizer, Trainer, TrainingArguments

from .train import DATA, load


class Posts(torch.utils.data.Dataset):
    def __init__(self, tokenizer, texts, y):
        self.x = tokenizer(texts, truncation=True, padding=True, max_length=384)
        self.y = y

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        item = {k: torch.tensor(v[i]) for k, v in self.x.items()}
        item["labels"] = torch.tensor(self.y[i], dtype=torch.float)
        return item


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DATA)
    ap.add_argument("--model", default="distilroberta-base")
    ap.add_argument("--epochs", type=float, default=8)
    ap.add_argument("--out", default="models/transformer")
    args = ap.parse_args()

    texts, labels = load(args.data)
    mlb = MultiLabelBinarizer()
    y = mlb.fit_transform(labels)
    x_tr, x_te, y_tr, y_te = train_test_split(texts, y, test_size=0.25, random_state=42)
    tok = AutoTokenizer.from_pretrained(args.model)
    # problem_type makes the model use Binary Cross-Entropy with logits (one sigmoid per label)
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model, num_labels=len(mlb.classes_), problem_type="multi_label_classification",
        id2label=dict(enumerate(mlb.classes_)), label2id={c: i for i, c in enumerate(mlb.classes_)})
    trainer = Trainer(
        model=model, train_dataset=Posts(tok, x_tr, y_tr),
        args=TrainingArguments(args.out, num_train_epochs=args.epochs, per_device_train_batch_size=8,
                               learning_rate=3e-5, save_strategy="no", report_to="none", logging_steps=10))
    trainer.train()
    logits = trainer.predict(Posts(tok, x_te, y_te)).predictions
    pred = (1 / (1 + np.exp(-logits)) >= 0.5).astype(int)
    print("Test micro F1:", round(f1_score(y_te, pred, average="micro", zero_division=0), 3))
    trainer.save_model(args.out)
    tok.save_pretrained(args.out)


if __name__ == "__main__":
    main()
