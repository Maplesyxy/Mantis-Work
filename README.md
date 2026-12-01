# Mantis Work

Code and data from my work on the Mantis data platform (Kellis Lab, MIT CSAIL), 2025–2026. Three independent pieces:

| Folder | What it is |
| --- | --- |
| [`ClinTox_Clinical_trial_preds/`](ClinTox_Clinical_trial_preds) | Clinical-trial toxicity prediction on the TDC ClinTox dataset |
| [`GapMaps_/`](GapMaps_) | Crawler for the gap-map.org API plus the scraped tables |
| [`NYtimes/`](NYtimes) | Crawler for the New York Times APIs plus the article datasets it produced |

## 1. Clinical trial outcome prediction (ClinTox)

**Task.** Given a drug's SMILES string, predict whether it failed clinical trials for toxicity. Data is the `ClinTox` single-prediction task from [Therapeutics Data Commons](https://tdcommons.ai/) (1,478 molecules; `clintox.tab`, with the split used in `train.csv` / `test.csv` at the repo root). Metric is AUROC.

**Models, in the order they were built.**

| Notebook | Approach | Test AUROC |
| --- | --- | --- |
| `ClinTox0.661.ipynb` | Feed-forward classifier on Morgan fingerprints | 0.666 |
| `ClinTox0.689.ipynb` | Same, tuned | 0.690 |
| `ClinTox.ipynb` | Fingerprints + pretrained AffinityNet molecule embeddings | 0.735 |
| `ClinTox(0.847, 0.887).ipynb` | Transformer encoder over character-tokenized SMILES, LR / head-count sweep | 0.845 → **0.883** |
| `ClinTox(0_88_+_added_Layers).ipynb` | Deeper transformer; also runs the TDC `Caco2_Wang` regression benchmark over 5 seeds | — |
| `TDC_admet.ipynb` | Scaffolding for the TDC ADMET benchmark group | — |

Stack: PyTorch, RDKit, PyTDC, scikit-learn. The AffinityNet notebooks expect the pretrained weights (`AffinityNet10_SOTA.pt`) and `conplex_architectures_affinitynet10.py` on the Python path; both are too large to ship here. Notebooks were run on Colab, so the first cells mount Google Drive.

## 2. Gap Maps crawler

`gap_map_schema.py` pulls every endpoint of the [gap-map.org](https://gap-map.org) data API (schema, fields, gaps, capabilities, resources), flattens the nested JSON with pandas and writes one CSV per table:

| File | Rows | Columns |
| --- | --- | --- |
| `gap_map_fields.csv` | 83 | id, name, description, slug |
| `gap_map_gaps.csv` | 469 | id, name, description, field, foundational capabilities, tags |
| `gap_map_capabilities.csv` | 549 | id, name, slug, description, gaps, resources, tags |
| `gap_map_resources.csv` | 1,113 | id, title, url, summary, types |

```bash
pip install requests pandas
python GapMaps_/gap_map_schema.py   # writes the CSVs into the working directory
```

## 3. NYTimes crawler

`NYTimes_Crawler.ipynb` collects articles from three NYT Developer APIs and normalizes them into flat tables:

- **Archive API**, month by month from 2014 to 2025 (`edited_data.csv.zip`; a cleaned 50,000-row random sample is `edited_data_cleaned.csv.zip` at the repo root — 20 columns including headline, abstract, lead paragraph, section, keywords, byline, pub date, word count).
- **Top Stories API** → `nyt_top_stories.{json,csv}`
- **Most Popular API** → `nyt_most_popular.{json,csv}`
- **Article Search API** → `nyt_article_search.json`

The notebook reads the key from the `NYTIMES_API_KEY` environment variable. Get a free key at [developer.nytimes.com](https://developer.nytimes.com/); the Archive endpoint is rate-limited, so the crawler sleeps between calls and retries on HTTP 429.

```bash
export NYTIMES_API_KEY=your_key_here
jupyter notebook NYtimes/NYTimes_Crawler.ipynb
```

## Layout

```
.
├── ClinTox_Clinical_trial_preds/   notebooks + clintox.tab
├── GapMaps_/                       gap_map_schema.py + 4 CSVs
├── NYtimes/                        NYTimes_Crawler.ipynb + raw outputs
├── edited_data_cleaned.csv.zip     50K-article NYT sample
├── train.csv / test.csv            ClinTox split used in the notebooks
└── README.md
```
