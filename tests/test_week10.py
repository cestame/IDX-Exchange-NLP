"""Tests for the Week 10 FastAPI application."""

import time

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import api.main as main_module
from api.main import app
from api.middleware import (
    RateLimitMiddleware,
    response_cache,
)


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_cache():
    """Prevent cached responses from affecting other tests."""
    response_cache.clear()

    yield

    # Keep normal endpoint tests below the rate limit.
    time.sleep(0.12)


# ---------------------------------------------------------
# General endpoints
# ---------------------------------------------------------

def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Real Estate NLP API"
    assert data["version"] == "1.0.0"
    assert data["documentation"] == "/docs"
    assert data["endpoint_count"] >= 8


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] in {
        "healthy",
        "degraded",
    }

    assert data["api"] == "Real Estate NLP API"


def test_openapi_schema():
    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    required_paths = {
        "/search",
        "/parse-query",
        "/extract-entities",
        "/summarize",
        "/check-compliance",
        "/classify-intent",
        "/check-answerability",
    }

    assert required_paths.issubset(paths.keys())


def test_process_time_header():
    response = client.get("/health")

    assert response.status_code == 200
    assert "x-process-time-ms" in response.headers


# ---------------------------------------------------------
# Request validation
# ---------------------------------------------------------

def test_search_rejects_empty_query():
    response = client.post(
        "/search",
        json={
            "query": "",
            "top_k": 10,
        },
    )

    assert response.status_code == 422


def test_search_rejects_large_top_k():
    response = client.post(
        "/search",
        json={
            "query": "homes in Irvine",
            "top_k": 100,
        },
    )

    assert response.status_code == 422


def test_search_rejects_zero_top_k():
    response = client.post(
        "/search",
        json={
            "query": "homes in Irvine",
            "top_k": 0,
        },
    )

    assert response.status_code == 422


def test_text_endpoint_rejects_empty_text():
    response = client.post(
        "/check-compliance",
        json={
            "text": "",
        },
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# Query parsing
# ---------------------------------------------------------

def test_parse_query():
    response = client.post(
        "/parse-query",
        json={
            "query": (
                "3 bed in Irvine under 700k"
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["query"] == (
        "3 bed in Irvine under 700k"
    )

    assert data["filters"]["bedrooms"] == 3
    assert data["filters"]["price_max"] == 700000
    assert data["filters"]["city"] == "Irvine"


# ---------------------------------------------------------
# Entity extraction
# ---------------------------------------------------------

def test_extract_entities():
    response = client.post(
        "/extract-entities",
        json={
            "text": (
                "3 bedroom, 2.5 bathroom home "
                "with 2000 square feet"
            )
        },
    )

    assert response.status_code == 200

    entities = response.json()["entities"]

    assert entities["bedrooms"] == 3
    assert entities["bathrooms"] == 2.5
    assert entities["sqft"] == 2000


# ---------------------------------------------------------
# Summarization
# ---------------------------------------------------------

def test_summarize_listing():
    response = client.post(
        "/summarize",
        json={
            "listing": {
                "L_ListingID": "TEST-001",
                "L_City": "Irvine",
                "beds": 3,
                "baths": 2,
                "price": 850000,
                "cleaned_remarks": (
                    "Beautifully updated home. "
                    "The private backyard includes "
                    "a swimming pool."
                ),
            },
            "signals": {
                "entities": {
                    "bedrooms": 3,
                    "bathrooms": 2,
                    "price": 850000,
                    "sqft": None,
                },
                "amenities": [
                    {
                        "term": "private backyard",
                        "category": (
                            "exterior_features"
                        ),
                    },
                    {
                        "term": "swimming pool",
                        "category": (
                            "exterior_features"
                        ),
                    },
                ],
                "keywords": {
                    "condition": ["updated"],
                    "location": [],
                },
            },
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["listing_id"] == "TEST-001"
    assert "Irvine" in data["summary"]
    assert "3 bedrooms" in data["summary"]
    assert "$850,000" in data["summary"]


# ---------------------------------------------------------
# Compliance
# ---------------------------------------------------------

def test_compliance_clean_listing():
    response = client.post(
        "/check-compliance",
        json={
            "text": (
                "Updated home with a private "
                "backyard."
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["compliant"] is True
    assert data["can_publish"] is True
    assert data["summary"]["total"] == 0


def test_compliance_error():
    response = client.post(
        "/check-compliance",
        json={
            "text": (
                "Adults only community. "
                "No children allowed."
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["compliant"] is False
    assert data["can_publish"] is False
    assert data["summary"]["errors"] == 2


def test_compliance_warning():
    response = client.post(
        "/check-compliance",
        json={
            "text": (
                "Home in a diverse neighborhood."
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["compliant"] is False
    assert data["can_publish"] is True
    assert data["requires_review"] is True
    assert data["summary"]["warnings"] == 1


# ---------------------------------------------------------
# Intent classification
# ---------------------------------------------------------

def test_intent_classification():
    response = client.post(
        "/classify-intent",
        json={
            "query": (
                "schedule a home tour tomorrow"
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["intent"] in {
        "browsing",
        "researching",
        "high_intent_inquiry",
    }

    assert 0 <= data["confidence"] <= 1
    assert isinstance(data["uncertain"], bool)
    assert len(data["scores"]) == 3


# ---------------------------------------------------------
# Answerability
# ---------------------------------------------------------

def test_answerable_query():
    response = client.post(
        "/check-answerability",
        json={
            "query": (
                "3 bedroom home in Irvine "
                "under 700k"
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answerable"] is True
    assert data["filters"]["city"] == "Irvine"


def test_unanswerable_query():
    response = client.post(
        "/check-answerability",
        json={
            "query": (
                "15 bedroom home in Irvine"
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answerable"] is False
    assert "Bedroom count" in data["message"]


# ---------------------------------------------------------
# Semantic search
# ---------------------------------------------------------

class DummySemanticSearcher:
    """Avoid loading the transformer during unit tests."""

    def search(
        self,
        query,
        top_k=10,
    ):
        return [
            (
                (
                    "Test listing with a pool "
                    "and mountain view."
                ),
                0.91,
            )
        ][:top_k]


def test_semantic_search(monkeypatch):
    monkeypatch.setattr(
        main_module,
        "get_semantic_searcher",
        lambda: DummySemanticSearcher(),
    )

    response = client.post(
        "/search",
        json={
            "query": (
                "home with pool and mountain view"
            ),
            "top_k": 1,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 1
    assert data["cached"] is False
    assert data["results"][0]["score"] == 0.91
    assert "pool" in (
        data["results"][0]["remarks"].lower()
    )


# ---------------------------------------------------------
# Response caching
# ---------------------------------------------------------

def test_repeated_search_uses_cache(monkeypatch):
    monkeypatch.setattr(
        main_module,
        "get_semantic_searcher",
        lambda: DummySemanticSearcher(),
    )

    request_body = {
        "query": "home with pool",
        "top_k": 1,
    }

    first_response = client.post(
        "/search",
        json=request_body,
    )

    second_response = client.post(
        "/search",
        json=request_body,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert first_response.json()["cached"] is False
    assert second_response.json()["cached"] is True


def test_cache_statistics():
    response_cache.set(
        "test-key",
        {"value": "test"},
    )

    response = client.get("/cache/stats")

    assert response.status_code == 200

    data = response.json()

    assert data["entries"] >= 1
    assert data["ttl_seconds"] == 300


def test_clear_cache():
    response_cache.set(
        "test-key",
        {"value": "test"},
    )

    response = client.delete("/cache")

    assert response.status_code == 200
    assert response_cache.stats()["entries"] == 0


# ---------------------------------------------------------
# Rate limiting
# ---------------------------------------------------------

def test_rate_limiting():
    rate_test_app = FastAPI()

    rate_test_app.add_middleware(
        RateLimitMiddleware,
        requests_per_second=10,
        window_seconds=1.0,
    )

    @rate_test_app.get("/limited")
    def limited_endpoint():
        return {"message": "ok"}

    rate_client = TestClient(
        rate_test_app
    )

    responses = [
        rate_client.get("/limited")
        for _ in range(11)
    ]

    successful = sum(
        response.status_code == 200
        for response in responses
    )

    limited = sum(
        response.status_code == 429
        for response in responses
    )

    assert successful == 10
    assert limited == 1
    assert (
        responses[-1].json()["detail"]
        == (
            "Rate limit exceeded. Maximum is "
            "10 requests per second per IP."
        )
    )
