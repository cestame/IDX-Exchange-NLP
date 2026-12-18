# Real Estate Listing Intelligence

An NLP service for MLS listings. It turns plain-language home searches into filters, ranks listings by meaning, writes short listing summaries, and screens remarks for Fair Housing concerns.

Built by Ame Wang during the 12-week IDX Exchange NLP internship. The components run behind a FastAPI service, with a Streamlit app on top.

**[Watch the demo video](https://youtu.be/QGImEeGA7l4)** · [Final report](docs/Ame%20Wang%20IDX%20Exchange%20NLP%20Final%20Report.pdf) · [Slides](docs/Ame%20Wang%20IDX%20Exchange%20NLP%20Slides.pdf)

## What it does

| Capability | Method | Code |
|---|---|---|
| Text cleaning | Rules for Unicode, prices, measurements and abbreviations | `scripts/text_cleaning.py` |
| Entity extraction | Regex plus a 200-term taxonomy | `scripts/entity_extractor.py` |
| Query parsing | Regex and taxonomy to filters and parameterized SQL | `scripts/query_parser.py` |
| Semantic search | `all-MiniLM-L6-v2` embeddings and a FAISS index | `scripts/semantic_search.py` |
| Listing signals | Structured fields, amenities and keywords | `scripts/signal_extractor.py` |
| Intent classification | TF-IDF and logistic regression | `scripts/query_intent_classifier.py` |
| Summarization | Facts template plus one sentence from the remarks | `scripts/listing_summarizer.py` |
| Answerability | Schema checks, with a reason when a query can't be answered | `scripts/answerability_checker.py` |
| Fair Housing screening | Contextual patterns with error, warning and info levels | `scripts/compliance_checker.py` |

## Architecture

```mermaid
flowchart LR
    subgraph Offline
        A[(MySQL<br>rets_property)] --> B[Text cleaner]
        B --> C[Signals and taxonomy]
        B --> D[Embeddings and<br>FAISS index]
    end
    subgraph Online
        U[User] --> S[Streamlit app]
        S --> F[FastAPI service<br>validation, cache, rate limit, logs]
        F --> Q[Query parser, intent,<br>answerability]
        F --> R[Semantic search]
        F --> N[Entities, summaries,<br>compliance]
    end
    D --> R
```

For a search, the API parses the query and returns the closest listings by meaning. The Streamlit app asks for 50 candidates, joins them to their structured records, and keeps only those that match the parsed filters.

## Quick start

The processed sample data, search index and trained intent model are in the repository, so you don't need MySQL to run the API or the app.

You need Python 3.14, the version this project was developed with, or Docker. The first search downloads the embedding model from Hugging Face, so it needs internet access.

### 1. Install

```bash
git clone https://github.com/cestame/IDX-Exchange-NLP.git
cd IDX-Exchange-NLP

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m nltk.downloader punkt punkt_tab
```

These commands are for Linux, macOS or WSL. On Windows, use WSL: some file names in the repository aren't valid on Windows drives.

### 2. Start the API

```bash
uvicorn api.main:app --port 8000
```

Or with Docker:

```bash
docker build -t real-estate-nlp-api .
docker run --rm --name real-estate-nlp-api -p 8000:8000 real-estate-nlp-api
```

Use one or the other, since both need port 8000. Interactive docs are at <http://localhost:8000/docs>.

### 3. Start the app

In a second terminal, with the virtual environment active:

```bash
streamlit run demo/app.py
```

Open <http://localhost:8501> and try `3 bedroom home in Irvine`.

## API

| Method | Path | Purpose | Body |
|---|---|---|---|
| GET | `/` | API information | |
| GET | `/health` | Check that required files exist | |
| POST | `/search` | Semantic search, plus parsed filters | `query`, `top_k` (1–50, default 10) |
| POST | `/parse-query` | Query to structured filters | `query` |
| POST | `/classify-intent` | Browsing, researching or high intent | `query` |
| POST | `/check-answerability` | Can this query be answered, and why not | `query` |
| POST | `/extract-entities` | Beds, baths, price, square feet, amenities | `text` |
| POST | `/summarize` | Short listing summary | `listing`, `signals` |
| POST | `/check-compliance` | Fair Housing screening | `text` |
| GET | `/cache/stats` | Cache statistics | |
| DELETE | `/cache` | Clear the cache | |

Responses are cached in memory for 5 minutes. Requests are limited to 10 per second per IP address.

Example:

```bash
curl -X POST http://localhost:8000/parse-query \
  -H "Content-Type: application/json" \
  -d '{"query": "3 bed in Irvine with community pool under 700k"}'
```

```json
{
  "query": "3 bed in Irvine with community pool under 700k",
  "filters": {
    "price_max": 700000,
    "bedrooms": 3,
    "city": "Irvine",
    "amenities": ["community pool"]
  }
}
```

## Results

| Component | Result | Target | Evaluated on |
|---|---|---|---|
| Query parser | 90% exactly right | 90% | 50 queries |
| Entity extraction | 97.4% F1 (78.4% without amenities) | 85% | 200 listings |
| Semantic search | 25 of 50 top-5 results relevant | No relevance target | 10 queries |
| Search latency | Under 15 ms on average | Under 100 ms | 10,000 listings |
| Listing signals, structured | 100% | 90% | 1,000 listings |
| Listing signals, free text | 77.5% | 75% | 50 listings |
| Intent classifier | 95.2% accuracy | 80% | 42 held-out queries |
| Summaries | 0.420 ROUGE-L F1 | 0.40 | 20 listings |
| Compliance checker | 100% precision and recall | 80% and 100% | 53 examples |

How to read these:

- **Entities:** amenity labels were pre-filled by the extractor, so the amenity score is optimistic. The 78.4% covers beds, baths, price and square feet only.
- **Search:** relevance was measured in week 5, before the app enforced filters. It hasn't been measured again since.
- **Compliance:** the patterns were improved using the same 53 examples, so the score doesn't predict results on new wording.

Saved metrics are in `reports/`, and the weekly analysis is in `notebooks/`.

## Tests

Latest run: 368 tests passing, with 82.05% coverage of the core runtime code (goal: 70%). One-time training, evaluation, data preparation and benchmark scripts are excluded.

```bash
pip install pytest-cov
python -m pytest --cov --cov-report=term --cov-report=xml:reports/coverage.xml
```

`.coveragerc` sets which files are measured, and `reports/coverage.xml` holds the saved report. Two tests need `data/processed/listing_sample.csv`, which isn't in the repository. The search tests need the embedding model.

## Data

| Field in `rets_property` | Meaning | Name in processed files |
|---|---|---|
| `L_ListingID` | Listing identifier | `L_ListingID` |
| `L_Address` | Address | `L_Address` |
| `L_City` | City | `L_City` |
| `L_Keyword2` | Bedrooms | `beds` |
| `LM_Dec_3` | Bathrooms | `baths` |
| `L_SystemPrice` | Current price | `price` |
| `L_Remarks` | Agent description | `remarks`, `cleaned_remarks` |

The project uses a random sample of 1,000 listings whose remarks are longer than 50 characters.

### Rebuild from the database (optional)

Put the SQL files in `data/raw/`, then run:

```bash
docker compose up -d                            # starts MySQL only
python scripts/data_loading.py                  # draws a new random sample
python -m scripts.clean_dataset
python -m scripts.build_search_index
python -m scripts.process_listing_signals
python -m scripts.run_week8                     # summaries
python -m scripts.train_intent_classifier
```

This replaces the sample in the repository, so saved metrics may no longer match it.

## Project structure

```text
api/          FastAPI app, request models, middleware
demo/         Streamlit app
scripts/      NLP components, data preparation and evaluation
tests/        pytest suite
notebooks/    Weekly exploration and analysis
reports/      Saved metrics, coverage and error analysis
docs/         Fair Housing screening guide
data/         Processed sample, taxonomy, index and schema
```

## Known limitations

- `/search` returns the parsed filters but doesn't apply them. The Streamlit app does, and only to the top 50 candidates.
- Home type, such as single-story, is parsed but not enforced in the app.
- "Mountain view" is also read as the city of Mountain View.
- The API has no authentication, and its cache and rate limit live in one process.

The compliance checker is a screening aid, not legal advice. A qualified person should review flagged listings. See [the Fair Housing guide](docs/fair_housing_compliance.md).

## Roadmap

1. Filter before ranking, inside `/search`
2. Host the API and the app
3. Build test sets labeled without seeing model output
4. Combine keyword and semantic ranking
5. Add authentication, automated checks on every push, and a full Docker Compose setup
6. Move to an approximate index for millions of listings
