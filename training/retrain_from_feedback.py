"""Active learning: add editor-approved posts from the database to the training data and retrain.

    python -m training.retrain_from_feedback
"""
import pandas as pd

from tagger.storage import Store
from tagger.taxonomy import Taxonomy

from .train import DATA, ROOT, train


def main():
    categories = {n for n, p in Taxonomy().parent.items() if p in ("Technology", "Lifestyle")}
    rows = [{"title": p["title"], "content": p["content"],
             "labels": ";".join(t for t in p["tags"] if t in categories)}
            for p in Store().posts()]
    rows = [r for r in rows if r["labels"]]
    if not rows:
        print("No editor-approved posts with a category yet. Nothing to do.")
        return
    merged = ROOT / "data" / "training_with_feedback.csv"
    df = pd.concat([pd.read_csv(DATA), pd.DataFrame(rows)]).drop_duplicates(["title", "content"], keep="last")
    df.to_csv(merged, index=False)
    print(f"Added {len(rows)} reviewed posts")
    train(merged, report=True)


if __name__ == "__main__":
    main()
