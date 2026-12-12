# Automated Content Tagging for Blogs

Data Science internship project: suggests categories, tags, named entities and SEO markup for a blog post.

## How it works
```
Blog (Markdown/HTML) -> cleaning (title x3, headings x2)
   -> 1. Category classifier   TF-IDF + one-vs-rest Logistic Regression, one threshold per class
   -> 2. Keyphrase extractor   noun phrases ranked by frequency x rarity, diversified with MMR
   -> 3. Named entities        spaCy (PERSON, ORG, PRODUCT, GPE)
   -> Taxonomy (synonyms, typo matching, category tree) -> tags + JSON-LD
```

## Run it
Needs Python 3.12 or 3.13.
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
streamlit run streamlit_app.py     # web app: http://localhost:8501
uvicorn api.main:app --reload      # API docs: http://localhost:8000/docs
python -m pytest                   # tests
```
The model trains itself on first use. After you change the training data, run `python -m training.train`
and restart the app.

## Results
| Dataset | Train / test | Micro F1 | Macro F1 |
|---|---|---|---|
| Reuters-21578, 90 labels, fixed 0.5 threshold | 7769 / 3019 | 0.878 | 0.507 |
| Reuters-21578, per-class thresholds | 7769 / 3019 | 0.877 | 0.545 |
| Demo blog set (synthetic, 8 labels) | 68 / 23 | 0.517 | 0.490 |

Reproduce: `python -m training.benchmark_reuters` and `python -m training.train`.

- Reuters is **news**, not blogs. It shows that the method works with enough data.
- Per-class thresholds improved macro F1 (rare labels) and left micro F1 about the same.
- `data/sample_blogs.csv` is a tiny, hand-made **synthetic** starter set. Its score is low and unstable.
  Replace it with a few hundred real labelled posts (columns `title, content, labels`; labels split by `;`).
  If you add a new category, also add it to `data/taxonomy.yaml`.

## Human in the loop
The API saves editor-approved tags. `python -m training.retrain_from_feedback` adds those posts
(categories only) to the training data and retrains. It reads the database set in `DATABASE_URL`.

## Compared with the project brief
| Brief | In this project |
|---|---|
| DistilRoBERTa / BERT classifier | TF-IDF + Logistic Regression in the app. `training/train_transformer.py` is an optional experiment |
| KeyBERT + MMR | MMR with statistical scoring. `USE_EMBEDDINGS=1` switches to sentence embeddings |
| spaCy lemmatization | spaCy is used for noun phrases and entities; no lemmatization |
| Knowledge graph / DAG | A tree (one parent per tag) in `data/taxonomy.yaml` |
| PostgreSQL | SQLite by default, PostgreSQL through `DATABASE_URL` (not tested against a live server) |
| Redis, ONNX quantisation, CMS plugins | Not built (in-memory cache only) - future work |
| Related articles, JSON-LD, REST API | Built |

The optional transformer and embedding code was only run with a tiny random model to check that it executes.
It has not been run with the real DistilRoBERTa or MiniLM weights.

## Known limitations
- English only.
- The small spaCy model sometimes labels tool names or people wrongly.
- Keyphrases can include generic words ("model", "image"); this is why an editor reviews them.
- The business figures in the brief (80% time saved, 15-25% more page views) are not measured here.
