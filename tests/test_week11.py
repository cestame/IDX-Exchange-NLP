"""Tests for the Week 11 product integration demo."""

import pandas as pd
import pytest

from demo.app import (
    amenity_terms,
    canonical_listing,
    filter_semantic_results,
    format_count,
    format_price,
    keyword_search,
    keyword_tokens,
    matches_filters,
    normalize_listing_id,
)


@pytest.fixture
def irvine_listing():
    return {
        "listing_id": "TEST-001",
        "city": "Irvine",
        "address": "123 Test Street",
        "beds": 3.0,
        "baths": 2.0,
        "price": 850000.0,
        "remarks": (
            "Updated Irvine home with a private pool "
            "and community tennis courts."
        ),
    }


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (12345, "12345"),
        (12345.0, "12345"),
        ("12345", "12345"),
        (None, ""),
    ],
)
def test_normalize_listing_id(value, expected):
    assert normalize_listing_id(value) == expected


def test_canonical_listing_uses_cleaned_remarks():
    record = {
        "L_ListingID": 100,
        "L_City": "Irvine",
        "L_Address": "1 Main Street",
        "beds": 3,
        "baths": 2,
        "price": 800000,
        "remarks": "Original remarks.",
        "cleaned_remarks": "Cleaned remarks.",
    }

    listing = canonical_listing(record)

    assert listing["listing_id"] == 100
    assert listing["city"] == "Irvine"
    assert listing["remarks"] == "Cleaned remarks."


def test_canonical_listing_falls_back_to_original_remarks():
    record = {
        "L_ListingID": 100,
        "remarks": "Original remarks.",
        "cleaned_remarks": float("nan"),
    }

    listing = canonical_listing(record)

    assert listing["remarks"] == "Original remarks."


def test_city_filter_matches(irvine_listing):
    filters = {"city": "Irvine"}

    assert matches_filters(
        irvine_listing,
        filters,
    )


def test_city_filter_rejects_wrong_city(irvine_listing):
    filters = {"city": "Anaheim"}

    assert not matches_filters(
        irvine_listing,
        filters,
    )


def test_multiple_city_filter(irvine_listing):
    filters = {
        "cities": [
            "Anaheim",
            "Irvine",
        ]
    }

    assert matches_filters(
        irvine_listing,
        filters,
    )


def test_exact_bedroom_filter(irvine_listing):
    assert matches_filters(
        irvine_listing,
        {"bedrooms": 3},
    )

    assert not matches_filters(
        irvine_listing,
        {"bedrooms": 4},
    )


def test_minimum_bedroom_filter(irvine_listing):
    assert matches_filters(
        irvine_listing,
        {"bedrooms_min": 2},
    )

    assert not matches_filters(
        irvine_listing,
        {"bedrooms_min": 4},
    )


def test_maximum_bedroom_filter(irvine_listing):
    assert matches_filters(
        irvine_listing,
        {"bedrooms_max": 3},
    )

    assert not matches_filters(
        irvine_listing,
        {"bedrooms_max": 2},
    )


def test_exact_bathroom_filter(irvine_listing):
    assert matches_filters(
        irvine_listing,
        {"bathrooms": 2},
    )

    assert not matches_filters(
        irvine_listing,
        {"bathrooms": 3},
    )


def test_bathroom_range_filters(irvine_listing):
    assert matches_filters(
        irvine_listing,
        {
            "bathrooms_min": 1.5,
            "bathrooms_max": 2.5,
        },
    )

    assert not matches_filters(
        irvine_listing,
        {"bathrooms_min": 3},
    )


def test_price_maximum_filter(irvine_listing):
    assert matches_filters(
        irvine_listing,
        {"price_max": 900000},
    )

    assert not matches_filters(
        irvine_listing,
        {"price_max": 800000},
    )


def test_price_minimum_filter(irvine_listing):
    assert matches_filters(
        irvine_listing,
        {"price_min": 800000},
    )

    assert not matches_filters(
        irvine_listing,
        {"price_min": 900000},
    )


def test_amenity_filter(irvine_listing):
    assert matches_filters(
        irvine_listing,
        {"amenities": ["pool"]},
    )

    assert not matches_filters(
        irvine_listing,
        {"amenities": ["ocean view"]},
    )


def test_excluded_amenity_filter(irvine_listing):
    assert not matches_filters(
        irvine_listing,
        {"excluded_amenities": ["pool"]},
    )

    assert matches_filters(
        irvine_listing,
        {
            "excluded_amenities": [
                "solar panels",
            ]
        },
    )


def test_amenity_terms_accept_dictionary_values():
    values = [
        {"term": "pool"},
        "tennis courts",
    ]

    assert amenity_terms(values) == [
        "pool",
        "tennis courts",
    ]


def test_combined_filters(irvine_listing):
    filters = {
        "city": "Irvine",
        "bedrooms": 3,
        "bathrooms_min": 2,
        "price_max": 900000,
        "amenities": ["pool"],
    }

    assert matches_filters(
        irvine_listing,
        filters,
    )


def test_filter_semantic_results(irvine_listing):
    lookup = {
        "TEST-001": irvine_listing,
        "TEST-002": {
            **irvine_listing,
            "listing_id": "TEST-002",
            "city": "Anaheim",
        },
    }

    results = [
        {
            "listing_id": "TEST-001",
            "score": 0.90,
        },
        {
            "listing_id": "TEST-002",
            "score": 0.80,
        },
    ]

    filtered = filter_semantic_results(
        results=results,
        filters={"city": "Irvine"},
        lookup=lookup,
        limit=10,
    )

    assert len(filtered) == 1
    assert filtered[0]["listing_id"] == "TEST-001"
    assert filtered[0]["score"] == pytest.approx(0.90)


def test_filter_semantic_results_respects_limit(
    irvine_listing,
):
    lookup = {
        str(number): {
            **irvine_listing,
            "listing_id": str(number),
        }
        for number in range(5)
    }

    results = [
        {
            "listing_id": str(number),
            "score": 1.0 - number / 10,
        }
        for number in range(5)
    ]

    filtered = filter_semantic_results(
        results=results,
        filters={"city": "Irvine"},
        lookup=lookup,
        limit=2,
    )

    assert len(filtered) == 2


def test_keyword_tokens_remove_stopwords():
    tokens = keyword_tokens(
        "show me a home in Irvine with a pool"
    )

    assert "show" not in tokens
    assert "with" not in tokens
    assert "irvine" in tokens
    assert "pool" in tokens


def test_keyword_search_applies_filters():
    dataframe = pd.DataFrame(
        [
            {
                "L_ListingID": "1",
                "L_City": "Irvine",
                "L_Address": "1 Pool Street",
                "beds": 3,
                "baths": 2,
                "price": 850000,
                "remarks": (
                    "Three bedroom home with pool."
                ),
                "cleaned_remarks": (
                    "Three bedroom home with pool."
                ),
            },
            {
                "L_ListingID": "2",
                "L_City": "Anaheim",
                "L_Address": "2 Pool Street",
                "beds": 3,
                "baths": 2,
                "price": 800000,
                "remarks": (
                    "Three bedroom home with pool."
                ),
                "cleaned_remarks": (
                    "Three bedroom home with pool."
                ),
            },
        ]
    )

    results = keyword_search(
        query="3 bedroom home in Irvine with pool",
        dataframe=dataframe,
        filters={
            "city": "Irvine",
            "bedrooms": 3,
            "amenities": ["pool"],
        },
        top_k=5,
    )

    assert len(results) == 1
    assert results[0]["listing_id"] == "1"
    assert results[0]["city"] == "Irvine"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (3, "3"),
        (3.0, "3"),
        (2.5, "2.5"),
        (None, "Unknown"),
    ],
)
def test_format_count(value, expected):
    assert format_count(value) == expected


def test_format_price():
    assert format_price(850000) == "$850,000"
    assert format_price(None) == "Price unavailable"
