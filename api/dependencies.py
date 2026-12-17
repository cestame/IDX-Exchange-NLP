"""Load and reuse NLP services for the Week 10 API."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from scripts.answerability_checker import AnswerabilityChecker
from scripts.compliance_checker import ComplianceChecker
from scripts.entity_extractor import EntityExtractor
from scripts.listing_summarizer import ListingSummarizer
from scripts.query_intent_classifier import QueryIntentClassifier
from scripts.query_parser import QueryParser
from scripts.schema_validator import SchemaValidator
from scripts.semantic_search import SemanticSearcher


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROCESSED_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
)

TAXONOMY_FILE = (
    PROCESSED_DIR
    / "taxonomy.json"
)

INTENT_MODEL_FILE = (
    PROCESSED_DIR
    / "query_intent_classifier.joblib"
)

SEARCH_INDEX_FILE = (
    PROCESSED_DIR
    / "listings.faiss"
)

SEARCH_LISTINGS_FILE = (
    PROCESSED_DIR
    / "search_listings.csv"
)


def require_file(file_path: Path) -> Path:
    """Raise a clear error when a required asset is missing."""
    if not file_path.exists():
        raise FileNotFoundError(
            f"Required file was not found: {file_path}"
        )

    return file_path


@lru_cache(maxsize=1)
def get_taxonomy() -> dict[str, Any]:
    """Load the Week 1 taxonomy once."""
    file_path = require_file(TAXONOMY_FILE)

    with open(
        file_path,
        encoding="utf-8",
    ) as file:
        return json.load(file)


@lru_cache(maxsize=1)
def get_query_parser() -> QueryParser:
    """Create and reuse the Week 4 query parser."""
    return QueryParser()


@lru_cache(maxsize=1)
def get_schema_validator() -> SchemaValidator:
    """Create and reuse the Week 4 schema validator."""
    return SchemaValidator()


@lru_cache(maxsize=1)
def get_entity_extractor() -> EntityExtractor:
    """Create and reuse the Week 3 entity extractor."""
    return EntityExtractor()


@lru_cache(maxsize=1)
def get_listing_summarizer() -> ListingSummarizer:
    """Create and reuse the Week 8 listing summarizer."""
    return ListingSummarizer()


@lru_cache(maxsize=1)
def get_compliance_checker() -> ComplianceChecker:
    """Create and reuse the Week 9 compliance checker."""
    return ComplianceChecker()


@lru_cache(maxsize=1)
def get_answerability_checker() -> AnswerabilityChecker:
    """Create the Week 8 answerability checker."""
    return AnswerabilityChecker(
        query_parser=get_query_parser(),
        schema_validator=get_schema_validator(),
        taxonomy=get_taxonomy(),
    )


@lru_cache(maxsize=1)
def get_intent_classifier() -> QueryIntentClassifier:
    """Load and reuse the trained Week 7 intent model."""
    model_path = require_file(INTENT_MODEL_FILE)

    classifier = QueryIntentClassifier()

    classifier.load(
        str(model_path)
    )

    return classifier


@lru_cache(maxsize=1)
def get_semantic_searcher() -> SemanticSearcher:
    """Load and reuse the Week 5 FAISS search index."""
    index_path = require_file(SEARCH_INDEX_FILE)
    listings_path = require_file(
        SEARCH_LISTINGS_FILE
    )

    searcher = SemanticSearcher()

    searcher.load_index(
        str(index_path),
        str(listings_path),
    )

    return searcher


def get_service_status() -> dict[str, bool]:
    """Report whether the API's required files exist."""
    return {
        "taxonomy": TAXONOMY_FILE.exists(),
        "intent_model": INTENT_MODEL_FILE.exists(),
        "search_index": SEARCH_INDEX_FILE.exists(),
        "search_listings": (
            SEARCH_LISTINGS_FILE.exists()
        ),
    }
