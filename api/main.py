"""Week 10 FastAPI application for the real-estate NLP project."""

import hashlib
import json
import logging
from typing import Any

from fastapi import FastAPI, HTTPException

from api.dependencies import (
    get_answerability_checker,
    get_compliance_checker,
    get_entity_extractor,
    get_intent_classifier,
    get_listing_summarizer,
    get_query_parser,
    get_semantic_searcher,
    get_service_status,
)
from api.middleware import (
    RateLimitMiddleware,
    RequestLoggingMiddleware,
    response_cache,
)
from api.models import (
    AnswerabilityResponse,
    CacheStatsResponse,
    ComplianceRequest,
    ComplianceResponse,
    EntityResponse,
    HealthResponse,
    IntentResponse,
    MessageResponse,
    QueryParseResponse,
    QueryRequest,
    SearchRequest,
    SearchResponse,
    SearchResult,
    SummarizeRequest,
    SummaryResponse,
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    ),
)

logger = logging.getLogger("real_estate_nlp_api")


app = FastAPI(
    title="Real Estate NLP API",
    description=(
        "REST API exposing semantic search, query parsing, "
        "entity extraction, summarization, intent "
        "classification, answerability, and Fair Housing "
        "compliance screening."
    ),
    version="1.0.0",
)


app.add_middleware(
    RequestLoggingMiddleware,
)

app.add_middleware(
    RateLimitMiddleware,
    requests_per_second=10,
    window_seconds=1.0,
)


def make_cache_key(
    endpoint: str,
    payload: dict[str, Any],
) -> str:
    """Create a stable cache key from an endpoint and payload."""
    serialized = json.dumps(
        payload,
        sort_keys=True,
        default=str,
    )

    digest = hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()

    return f"{endpoint}:{digest}"


def normalize_search_result(
    item,
) -> SearchResult:
    """Convert different Week 5 result formats into one API format."""
    score = 0.0
    listing = item

    # Week 5 commonly returns (listing, score).
    if (
        isinstance(item, (tuple, list))
        and len(item) >= 2
    ):
        listing = item[0]
        score = float(item[1])

    # Pandas Series and similar objects.
    if hasattr(listing, "to_dict"):
        listing = listing.to_dict()

    if isinstance(listing, dict):
        raw_score = listing.get(
            "score",
            listing.get("similarity", score),
        )

        return SearchResult(
            listing_id=listing.get(
                "L_ListingID",
                listing.get("listing_id"),
            ),
            city=listing.get(
                "L_City",
                listing.get("city"),
            ),
            address=listing.get(
                "L_Address",
                listing.get("address"),
            ),
            remarks=str(
                listing.get(
                    "cleaned_remarks",
                    listing.get(
                        "remarks",
                        listing.get(
                            "L_Remarks",
                            "",
                        ),
                    ),
                )
            ),
            score=float(raw_score),
        )

    return SearchResult(
        remarks=str(listing),
        score=score,
    )


# ---------------------------------------------------------
# General endpoints
# ---------------------------------------------------------

@app.get(
    "/",
    tags=["General"],
)
def api_root():
    """Return basic API information."""
    return {
        "name": "Real Estate NLP API",
        "version": "1.0.0",
        "documentation": "/docs",
        "health": "/health",
        "endpoint_count": 11,
    }


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["General"],
)
def health_check():
    """Confirm that the API and saved assets are available."""
    service_files = get_service_status()

    healthy = all(service_files.values())

    if healthy:
        status = "healthy"
    else:
        status = "degraded"

    return HealthResponse(
        status=status,
        api="Real Estate NLP API",
        version="1.0.0",
    )


# ---------------------------------------------------------
# Query parsing
# ---------------------------------------------------------

@app.post(
    "/parse-query",
    response_model=QueryParseResponse,
    tags=["Query Understanding"],
)
def parse_query(
    request: QueryRequest,
):
    """Parse a natural-language query into structured filters."""
    cache_key = make_cache_key(
        "parse-query",
        request.model_dump(),
    )

    cached = response_cache.get(cache_key)

    if cached is not None:
        return QueryParseResponse(**cached)

    try:
        filters = get_query_parser().parse(
            request.query
        )

        result = {
            "query": request.query,
            "filters": filters,
        }

        response_cache.set(
            cache_key,
            result,
        )

        return QueryParseResponse(**result)

    except Exception as error:
        logger.exception(
            "Query parsing failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Query parsing failed.",
        ) from error


# ---------------------------------------------------------
# Entity extraction
# ---------------------------------------------------------

@app.post(
    "/extract-entities",
    response_model=EntityResponse,
    tags=["NLP"],
)
def extract_entities(
    request: ComplianceRequest,
):
    """Extract structured entities from listing text."""
    cache_key = make_cache_key(
        "extract-entities",
        request.model_dump(),
    )

    cached = response_cache.get(cache_key)

    if cached is not None:
        return EntityResponse(**cached)

    try:
        entities = (
            get_entity_extractor()
            .extract_all(request.text)
        )

        result = {
            "text": request.text,
            "entities": entities,
        }

        response_cache.set(
            cache_key,
            result,
        )

        return EntityResponse(**result)

    except Exception as error:
        logger.exception(
            "Entity extraction failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Entity extraction failed.",
        ) from error


# ---------------------------------------------------------
# Summarization
# ---------------------------------------------------------

@app.post(
    "/summarize",
    response_model=SummaryResponse,
    tags=["NLP"],
)
def summarize_listing(
    request: SummarizeRequest,
):
    """Generate a concise listing summary."""
    cache_key = make_cache_key(
        "summarize",
        request.model_dump(),
    )

    cached = response_cache.get(cache_key)

    if cached is not None:
        return SummaryResponse(**cached)

    try:
        summary = (
            get_listing_summarizer()
            .summarize_listing(
                request.listing,
                request.signals,
            )
        )

        listing_id = request.listing.get(
            "L_ListingID",
            request.listing.get("listing_id"),
        )

        result = {
            "listing_id": listing_id,
            "summary": summary,
        }

        response_cache.set(
            cache_key,
            result,
        )

        return SummaryResponse(**result)

    except Exception as error:
        logger.exception(
            "Listing summarization failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Listing summarization failed.",
        ) from error


# ---------------------------------------------------------
# Compliance checking
# ---------------------------------------------------------

@app.post(
    "/check-compliance",
    response_model=ComplianceResponse,
    tags=["Compliance"],
)
def check_compliance(
    request: ComplianceRequest,
):
    """Screen listing remarks for Fair Housing concerns."""
    cache_key = make_cache_key(
        "check-compliance",
        request.model_dump(),
    )

    cached = response_cache.get(cache_key)

    if cached is not None:
        return ComplianceResponse(**cached)

    try:
        result = (
            get_compliance_checker()
            .check_listing(request.text)
        )

        response_cache.set(
            cache_key,
            result,
        )

        return ComplianceResponse(**result)

    except Exception as error:
        logger.exception(
            "Compliance screening failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Compliance screening failed.",
        ) from error


# ---------------------------------------------------------
# Intent classification
# ---------------------------------------------------------

@app.post(
    "/classify-intent",
    response_model=IntentResponse,
    tags=["Query Understanding"],
)
def classify_intent(
    request: QueryRequest,
):
    """Classify a real-estate query's language-based intent."""
    cache_key = make_cache_key(
        "classify-intent",
        request.model_dump(),
    )

    cached = response_cache.get(cache_key)

    if cached is not None:
        return IntentResponse(**cached)

    try:
        prediction = (
            get_intent_classifier()
            .predict_with_details(request.query)
        )

        result = {
            "query": request.query,
            "intent": prediction["intent"],
            "confidence": prediction["confidence"],
            "uncertain": prediction["uncertain"],
            "scores": prediction["scores"],
        }

        response_cache.set(
            cache_key,
            result,
        )

        return IntentResponse(**result)

    except Exception as error:
        logger.exception(
            "Intent classification failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Intent classification failed.",
        ) from error


# ---------------------------------------------------------
# Answerability
# ---------------------------------------------------------

@app.post(
    "/check-answerability",
    response_model=AnswerabilityResponse,
    tags=["Query Understanding"],
)
def check_answerability(
    request: QueryRequest,
):
    """Determine whether a query can be answered."""
    cache_key = make_cache_key(
        "check-answerability",
        request.model_dump(),
    )

    cached = response_cache.get(cache_key)

    if cached is not None:
        return AnswerabilityResponse(**cached)

    try:
        answerability = (
            get_answerability_checker()
            .check_pre_query(request.query)
        )

        result = {
            "query": request.query,
            "answerable": (
                answerability["answerable"]
            ),
            "message": answerability["message"],
            "filters": answerability["filters"],
        }

        response_cache.set(
            cache_key,
            result,
        )

        return AnswerabilityResponse(**result)

    except Exception as error:
        logger.exception(
            "Answerability checking failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Answerability checking failed.",
        ) from error


# ---------------------------------------------------------
# Semantic search
# ---------------------------------------------------------

@app.post(
    "/search",
    response_model=SearchResponse,
    tags=["Search"],
)
def search_listings(
    request: SearchRequest,
):
    """Run semantic search and parse query filters."""
    cache_key = make_cache_key(
        "search",
        request.model_dump(),
    )

    cached = response_cache.get(cache_key)

    if cached is not None:
        cached_result = dict(cached)
        cached_result["cached"] = True

        return SearchResponse(
            **cached_result
        )

    try:
        filters = get_query_parser().parse(
            request.query
        )

        raw_results = (
            get_semantic_searcher()
            .search(
                request.query,
                top_k=request.top_k,
            )
        )

        results = [
            normalize_search_result(item)
            for item in raw_results
        ]

        result = {
            "query": request.query,
            "filters": filters,
            "results": [
                item.model_dump()
                for item in results
            ],
            "count": len(results),
            "cached": False,
        }

        response_cache.set(
            cache_key,
            result,
        )

        return SearchResponse(**result)

    except Exception as error:
        logger.exception(
            "Semantic search failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Semantic search failed.",
        ) from error


# ---------------------------------------------------------
# Cache endpoints
# ---------------------------------------------------------

@app.get(
    "/cache/stats",
    response_model=CacheStatsResponse,
    tags=["Administration"],
)
def cache_statistics():
    """Return current in-memory cache statistics."""
    return CacheStatsResponse(
        **response_cache.stats()
    )


@app.delete(
    "/cache",
    response_model=MessageResponse,
    tags=["Administration"],
)
def clear_cache():
    """Clear all cached API responses."""
    response_cache.clear()

    return MessageResponse(
        message="Response cache cleared."
    )
