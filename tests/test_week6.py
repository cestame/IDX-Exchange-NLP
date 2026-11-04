"""Tests for the Week 6 listing signal extractor."""

import json

import pytest

from scripts.entity_extractor import EntityExtractor
from scripts.signal_extractor import SignalExtractor


@pytest.fixture
def extractor():
    """Create one SignalExtractor for the tests."""
    entity_extractor = EntityExtractor()

    return SignalExtractor(
        taxonomy=entity_extractor.taxonomy_terms,
        entity_extractor=entity_extractor,
    )


def test_result_is_dictionary(extractor):
    listing = {
        "L_ListingID": "TEST-001",
        "remarks": "Beautiful updated home.",
    }

    result = extractor.extract_signals(listing)

    assert isinstance(result, dict)


def test_listing_id(extractor):
    listing = {
        "L_ListingID": "TEST-002",
        "remarks": "Beautiful home.",
    }

    result = extractor.extract_signals(listing)

    assert result["listing_id"] == "TEST-002"


def test_required_sections(extractor):
    listing = {
        "L_ListingID": "TEST-003",
        "remarks": "Updated home with a community pool.",
    }

    result = extractor.extract_signals(listing)

    assert "entities" in result
    assert "amenities" in result
    assert "keywords" in result


def test_keyword_sections(extractor):
    listing = {
        "L_ListingID": "TEST-004",
        "remarks": "Updated home with seller financing.",
    }

    result = extractor.extract_signals(listing)

    assert "condition" in result["keywords"]
    assert "financing" in result["keywords"]
    assert "location" in result["keywords"]


@pytest.mark.parametrize(
    "beds",
    [1, 2, 3, 4, 5],
)
def test_structured_bedrooms(extractor, beds):
    listing = {
        "L_ListingID": "BED-TEST",
        "beds": beds,
        "remarks": "Beautiful property.",
    }

    result = extractor.extract_signals(listing)

    assert result["entities"]["bedrooms"] == beds


@pytest.mark.parametrize(
    "baths",
    [1, 1.5, 2, 2.5, 3],
)
def test_structured_bathrooms(extractor, baths):
    listing = {
        "L_ListingID": "BATH-TEST",
        "baths": baths,
        "remarks": "Beautiful property.",
    }

    result = extractor.extract_signals(listing)

    assert result["entities"]["bathrooms"] == baths


@pytest.mark.parametrize(
    "price",
    [300000, 500000, 750000, 1000000],
)
def test_structured_price(extractor, price):
    listing = {
        "L_ListingID": "PRICE-TEST",
        "price": price,
        "remarks": "Beautiful property.",
    }

    result = extractor.extract_signals(listing)

    assert result["entities"]["price"] == price


def test_text_bedroom_fallback(extractor):
    listing = {
        "L_ListingID": "TEXT-BED",
        "remarks": "This home has 3 bedrooms.",
    }

    result = extractor.extract_signals(listing)

    assert result["entities"]["bedrooms"] == 3


def test_text_bathroom_fallback(extractor):
    listing = {
        "L_ListingID": "TEXT-BATH",
        "remarks": "This home has 2.5 bathrooms.",
    }

    result = extractor.extract_signals(listing)

    assert result["entities"]["bathrooms"] == 2.5


def test_text_sqft(extractor):
    listing = {
        "L_ListingID": "TEXT-SQFT",
        "remarks": "The home offers 2000 square feet.",
    }

    result = extractor.extract_signals(listing)

    assert result["entities"]["sqft"] == 2000


def test_community_pool(extractor):
    listing = {
        "L_ListingID": "POOL-TEST",
        "remarks": "Residents enjoy a community pool.",
    }

    result = extractor.extract_signals(listing)

    terms = [
        item["term"]
        for item in result["amenities"]
    ]

    assert "community pool" in terms


def test_private_backyard(extractor):
    listing = {
        "L_ListingID": "YARD-TEST",
        "remarks": "The property includes a private backyard.",
    }

    result = extractor.extract_signals(listing)

    terms = [
        item["term"]
        for item in result["amenities"]
    ]

    assert "private backyard" in terms


def test_amenity_category(extractor):
    listing = {
        "L_ListingID": "CATEGORY-TEST",
        "remarks": "Residents enjoy a community pool.",
    }

    result = extractor.extract_signals(listing)

    pool = next(
        item
        for item in result["amenities"]
        if item["term"] == "community pool"
    )

    assert pool["category"] == "community_amenities"


@pytest.mark.parametrize(
    "word",
    [
        "updated",
        "remodeled",
        "renovated",
        "move-in ready",
        "new construction",
    ],
)
def test_condition_keywords(extractor, word):
    listing = {
        "L_ListingID": "CONDITION-TEST",
        "remarks": f"This is an {word} home.",
    }

    result = extractor.extract_signals(listing)

    assert word in result["keywords"]["condition"]


@pytest.mark.parametrize(
    "term",
    [
        "seller financing",
        "cash only",
        "lease option",
    ],
)
def test_financing_terms(extractor, term):
    listing = {
        "L_ListingID": "FINANCING-TEST",
        "remarks": f"This property offers {term}.",
    }

    result = extractor.extract_signals(listing)

    assert term in result["keywords"]["financing"]


@pytest.mark.parametrize(
    "feature",
    [
        "mountain view",
        "ocean view",
        "walking distance",
        "near shopping",
    ],
)
def test_location_features(extractor, feature):
    listing = {
        "L_ListingID": "LOCATION-TEST",
        "remarks": f"Home with {feature}.",
    }

    result = extractor.extract_signals(listing)

    assert feature in result["keywords"]["location"]


def test_empty_remarks(extractor):
    listing = {
        "L_ListingID": "EMPTY-TEST",
        "remarks": "",
    }

    result = extractor.extract_signals(listing)

    assert result["amenities"] == []
    assert result["keywords"]["condition"] == []
    assert result["keywords"]["financing"] == []
    assert result["keywords"]["location"] == []


def test_missing_remarks(extractor):
    listing = {
        "L_ListingID": "MISSING-TEST",
    }

    result = extractor.extract_signals(listing)

    assert result["amenities"] == []


def test_none_remarks(extractor):
    listing = {
        "L_ListingID": "NONE-TEST",
        "remarks": None,
    }

    result = extractor.extract_signals(listing)

    assert result["amenities"] == []


def test_json_serializable(extractor):
    listing = {
        "L_ListingID": "JSON-TEST",
        "beds": 3,
        "baths": 2,
        "price": 750000,
        "remarks": (
            "Updated home with a community pool "
            "and seller financing."
        ),
    }

    result = extractor.extract_signals(listing)

    encoded = json.dumps(result)

    assert isinstance(encoded, str)


def test_complete_example(extractor):
    listing = {
        "L_ListingID": "COMPLETE-TEST",
        "beds": 3,
        "baths": 2.5,
        "price": 850000,
        "remarks": (
            "Updated 2000 square feet home with a "
            "community pool, mountain view, and "
            "seller financing."
        ),
    }

    result = extractor.extract_signals(listing)

    assert result["listing_id"] == "COMPLETE-TEST"
    assert result["entities"]["bedrooms"] == 3
    assert result["entities"]["bathrooms"] == 2.5
    assert result["entities"]["price"] == 850000
    assert result["entities"]["sqft"] == 2000
    assert result["amenities"]
    assert result["keywords"]["condition"]
    assert result["keywords"]["financing"]
    assert result["keywords"]["location"]
