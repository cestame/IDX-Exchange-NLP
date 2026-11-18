"""Tests for Week 8 listing summarization and answerability."""

import math

import pandas as pd
import pytest

from scripts.answerability_checker import AnswerabilityChecker
from scripts.listing_summarizer import ListingSummarizer


class FakeQueryParser:
    """Small parser used to isolate answerability tests."""

    def parse(self, query):
        query_lower = query.lower()
        filters = {}

        if "irvine" in query_lower:
            filters["city"] = "Irvine"

        if "san diego" in query_lower:
            filters["city"] = "San Diego"

        if "15 bedroom" in query_lower:
            filters["bedrooms"] = 15
        elif "3 bedroom" in query_lower:
            filters["bedrooms"] = 3

        if "under 700k" in query_lower:
            filters["price_max"] = 700000

        if "pool" in query_lower:
            filters["amenities"] = ["pool"]

        if "gated community" in query_lower:
            filters["amenities"] = [
                "gated community"
            ]

        return filters


class FakeSchemaValidator:
    """Small validator used to isolate answerability tests."""

    def __init__(self):
        self.valid_cities = {
            "Irvine",
            "San Diego",
        }

    def validate_query(self, filters):
        errors = []

        if "city" in filters:
            if filters["city"] not in self.valid_cities:
                errors.append(
                    f"City '{filters['city']}' "
                    f"not found in database"
                )

        if "bedrooms" in filters:
            bedrooms = filters["bedrooms"]

            if bedrooms < 1 or bedrooms > 10:
                errors.append(
                    f"Bedroom count {bedrooms} "
                    f"seems invalid"
                )

        if "price_max" in filters:
            price = filters["price_max"]

            if price < 100000 or price > 10000000:
                errors.append(
                    f"Price {price} outside "
                    f"typical range"
                )

        return len(errors) == 0, errors


@pytest.fixture
def summarizer():
    return ListingSummarizer()


@pytest.fixture
def checker():
    taxonomy = {
        "terms": [
            {
                "term": "gated community",
                "category": "community_amenities",
            },
            {
                "term": "community pool",
                "category": "community_amenities",
            },
        ]
    }

    return AnswerabilityChecker(
        query_parser=FakeQueryParser(),
        schema_validator=FakeSchemaValidator(),
        taxonomy=taxonomy,
    )


def test_missing_none(summarizer):
    assert summarizer._is_missing(None)


def test_missing_empty_string(summarizer):
    assert summarizer._is_missing("")


def test_missing_nan(summarizer):
    assert summarizer._is_missing(math.nan)


def test_nonmissing_value(summarizer):
    assert not summarizer._is_missing(3)


def test_format_integer_count(summarizer):
    assert summarizer._format_count(3.0) == "3"


def test_format_decimal_count(summarizer):
    assert summarizer._format_count(2.5) == "2.5"


def test_format_price(summarizer):
    assert (
        summarizer._format_price(2649999)
        == "$2,649,999"
    )


def test_format_missing_price(summarizer):
    assert summarizer._format_price(None) is None


def test_feature_ranking(summarizer):
    signals = {
        "amenities": [
            {
                "term": "floor plan",
                "category": "layout",
            },
            {
                "term": "outdoor kitchen",
                "category": "exterior_features",
            },
            {
                "term": "private balcony",
                "category": "exterior_features",
            },
            {
                "term": "recessed lighting",
                "category": "interior_features",
            },
        ],
        "keywords": {
            "condition": ["updated"],
        },
    }

    features = summarizer._get_features(
        signals,
        limit=2,
    )

    assert features == [
        "outdoor kitchen",
        "private balcony",
    ]


def test_generic_feature_removed(summarizer):
    signals = {
        "amenities": [
            {
                "term": "full bathroom",
                "category": "layout",
            },
            {
                "term": "car garage",
                "category": "layout",
            },
            {
                "term": "quartz countertops",
                "category": "interior_features",
            },
        ]
    }

    features = summarizer._get_features(signals)

    assert "full bathroom" not in features
    assert "car garage" not in features
    assert "quartz countertops" in features


def test_duplicate_features_removed(summarizer):
    signals = {
        "amenities": [
            {
                "term": "community pool",
                "category": "community_amenities",
            },
            {
                "term": "community pool",
                "category": "community_amenities",
            },
        ]
    }

    features = summarizer._get_features(signals)

    assert features == ["community pool"]


def test_empty_remarks(summarizer):
    result = summarizer.extractive_summary("")

    assert result == ""


def test_non_string_remarks(summarizer):
    result = summarizer.extractive_summary(None)

    assert result == ""


def test_short_fragment_ignored(summarizer):
    remarks = (
        "Move in Ready Model! "
        "Welcome to this beautifully upgraded "
        "single-story home with a landscaped "
        "backyard and spacious kitchen."
    )

    result = summarizer.extractive_summary(
        remarks,
        num_sentences=1,
    )

    assert "Move in Ready Model" not in result
    assert "beautifully upgraded" in result


def test_complete_facts_sentence(summarizer):
    result = summarizer._build_facts_sentence(
        city="Irvine",
        beds=3,
        baths=2,
        price=700000,
    )

    assert result == (
        "This Irvine home offers 3 bedrooms "
        "and 2 bathrooms for $700,000."
    )


def test_singular_room_words(summarizer):
    result = summarizer._build_facts_sentence(
        city="Irvine",
        beds=1,
        baths=1,
        price=500000,
    )

    assert "1 bedroom" in result
    assert "1 bathroom" in result
    assert "1 bedrooms" not in result
    assert "1 bathrooms" not in result


def test_zero_bedrooms_omitted(summarizer):
    result = summarizer._build_facts_sentence(
        city="Crescent City",
        beds=0,
        baths=1,
        price=150000,
    )

    assert "0 bedrooms" not in result
    assert "1 bathroom" in result


def test_summary_contains_required_information(
    summarizer,
):
    listing = {
        "L_City": "Irvine",
        "beds": 3,
        "baths": 2,
        "price": 700000,
        "cleaned_remarks": (
            "This attractive Irvine home includes "
            "a large kitchen and comfortable living "
            "space for everyday use."
        ),
    }

    signals = {
        "entities": {
            "bedrooms": 3,
            "bathrooms": 2,
            "price": 700000,
            "sqft": 1800,
        },
        "amenities": [
            {
                "term": "community pool",
                "category": "community_amenities",
            },
            {
                "term": "private backyard",
                "category": "exterior_features",
            },
        ],
        "keywords": {
            "condition": [],
            "location": [],
        },
    }

    summary = summarizer.summarize_listing(
        listing,
        signals,
    )

    assert "Irvine" in summary
    assert "3 bedrooms" in summary
    assert "2 bathrooms" in summary
    assert "$700,000" in summary
    assert "community pool" in summary
    assert "private backyard" in summary


def test_summary_has_two_or_three_sentences(
    summarizer,
):
    listing = {
        "L_City": "Irvine",
        "beds": 3,
        "baths": 2,
        "price": 700000,
        "cleaned_remarks": (
            "This attractive Irvine home offers "
            "a spacious kitchen and comfortable "
            "living area."
        ),
    }

    signals = {
        "entities": {},
        "amenities": [],
        "keywords": {},
    }

    summary = summarizer.summarize_listing(
        listing,
        signals,
    )

    sentence_count = len(
        __import__("nltk").sent_tokenize(summary)
    )

    assert 2 <= sentence_count <= 3


def test_invalid_listing_input(summarizer):
    assert summarizer.summarize_listing(
        None,
        {},
    ) == ""


def test_valid_pre_query(checker):
    result = checker.check_pre_query(
        "3 bedroom home in Irvine under 700k"
    )

    assert result["answerable"] is True
    assert result["filters"]["city"] == "Irvine"
    assert result["filters"]["bedrooms"] == 3


def test_invalid_bedroom_count(checker):
    result = checker.check_pre_query(
        "15 bedroom home in Irvine"
    )

    assert result["answerable"] is False
    assert "Bedroom count" in result["message"]


def test_invalid_city(checker):
    result = checker.check_pre_query(
        "home in Fakeville"
    )

    assert result["answerable"] is False
    assert "Fakeville" in result["message"]


def test_taxonomy_phrase_not_invalid_city(checker):
    result = checker.check_pre_query(
        "homes in a gated community"
    )

    assert result["answerable"] is True


def test_unrelated_query(checker):
    result = checker.check_pre_query(
        "what is the weather tomorrow"
    )

    assert result["answerable"] is False
    assert "real-estate" in result["message"]


def test_empty_query(checker):
    result = checker.check_pre_query("")

    assert result["answerable"] is False
    assert "empty" in result["message"].lower()


def test_non_text_query(checker):
    result = checker.check_pre_query(None)

    assert result["answerable"] is False
    assert "text" in result["message"].lower()


def test_post_query_empty_dataframe(checker):
    result = checker.check_post_query(
        pd.DataFrame()
    )

    assert result["answerable"] is False
    assert "No listings" in result["message"]


def test_post_query_valid_dataframe(checker):
    results = pd.DataFrame(
        {
            "L_ListingID": [123],
            "L_City": ["Irvine"],
        }
    )

    result = checker.check_post_query(results)

    assert result["answerable"] is True


def test_post_query_all_null(checker):
    results = pd.DataFrame(
        {
            "L_ListingID": [None],
            "L_City": [None],
        }
    )

    result = checker.check_post_query(results)

    assert result["answerable"] is False
    assert "meaningful" in result["message"]


def test_post_query_empty_list(checker):
    result = checker.check_post_query([])

    assert result["answerable"] is False


def test_post_query_valid_list(checker):
    result = checker.check_post_query(
        [{"listing_id": 123}]
    )

    assert result["answerable"] is True


def test_post_query_none(checker):
    result = checker.check_post_query(None)

    assert result["answerable"] is False
