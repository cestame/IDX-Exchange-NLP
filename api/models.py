"""Pydantic request and response models for the Week 10 API."""

from typing import Any

from pydantic import BaseModel, Field


# ---------------------------------------------------------
# General API models
# ---------------------------------------------------------

class MessageResponse(BaseModel):
    """Basic API message."""

    message: str


class HealthResponse(BaseModel):
    """Health-check response."""

    status: str
    api: str
    version: str


# ---------------------------------------------------------
# Search
# ---------------------------------------------------------

class SearchRequest(BaseModel):
    """Request for semantic listing search."""

    query: str = Field(
        min_length=1,
        max_length=500,
        description="Natural-language real-estate search query",
        examples=[
            "3 bedroom home in Irvine under 900k with a pool"
        ],
    )

    top_k: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Maximum number of search results",
    )


class SearchResult(BaseModel):
    """One semantic-search result."""

    listing_id: str | int | None = None
    city: str | None = None
    address: str | None = None
    remarks: str
    score: float


class SearchResponse(BaseModel):
    """Semantic-search response."""

    query: str
    filters: dict[str, Any]
    results: list[SearchResult]
    count: int
    cached: bool = False


# ---------------------------------------------------------
# Query parsing
# ---------------------------------------------------------

class QueryRequest(BaseModel):
    """Request containing a natural-language query."""

    query: str = Field(
        min_length=1,
        max_length=500,
        description="Natural-language real-estate query",
        examples=[
            "3 bed in Irvine under 700k"
        ],
    )


class QueryParseResponse(BaseModel):
    """Structured filters extracted from a query."""

    query: str
    filters: dict[str, Any]


# ---------------------------------------------------------
# Entity extraction
# ---------------------------------------------------------

class TextRequest(BaseModel):
    """Request containing listing or query text."""

    text: str = Field(
        min_length=1,
        max_length=10000,
        description="Text to process",
        examples=[
            (
                "Three-bedroom, 2.5-bath home with "
                "2000 square feet and a community pool."
            )
        ],
    )


class EntityResponse(BaseModel):
    """Entities extracted from text."""

    text: str
    entities: dict[str, Any]


# ---------------------------------------------------------
# Summarization
# ---------------------------------------------------------

class SummarizeRequest(BaseModel):
    """Listing and signals used to create a summary."""

    listing: dict[str, Any] = Field(
        description=(
            "Listing record containing city, beds, baths, "
            "price, and remarks"
        ),
        examples=[
            {
                "L_ListingID": "TEST-001",
                "L_City": "Irvine",
                "beds": 3,
                "baths": 2,
                "price": 850000,
                "cleaned_remarks": (
                    "Beautifully updated home with a private "
                    "backyard and community pool."
                ),
            }
        ],
    )

    signals: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Week 6 entities, amenities, and keyword signals"
        ),
    )


class SummaryResponse(BaseModel):
    """Generated listing summary."""

    listing_id: str | int | None = None
    summary: str


# ---------------------------------------------------------
# Compliance checking
# ---------------------------------------------------------

class ComplianceRequest(BaseModel):
    """Listing text to screen for compliance concerns."""

    text: str = Field(
        min_length=1,
        max_length=10000,
        description="Listing remarks to check",
        examples=[
            "Updated home with a private backyard."
        ],
    )


class ComplianceResponse(BaseModel):
    """Fair Housing compliance-screening result."""

    compliant: bool
    can_publish: bool
    requires_review: bool
    violations: list[dict[str, Any]]
    summary: dict[str, int]


# ---------------------------------------------------------
# Intent classification
# ---------------------------------------------------------

class IntentResponse(BaseModel):
    """Language-based query-intent prediction."""

    query: str
    intent: str
    confidence: float
    uncertain: bool
    scores: dict[str, float]


# ---------------------------------------------------------
# Answerability
# ---------------------------------------------------------

class AnswerabilityResponse(BaseModel):
    """Result of checking whether a query is answerable."""

    query: str
    answerable: bool
    message: str
    filters: dict[str, Any]


# ---------------------------------------------------------
# Combined query understanding
# ---------------------------------------------------------

class QueryUnderstandingResponse(BaseModel):
    """Combined intent, filters, SQL, and parameters."""

    query: str
    intent: str
    confidence: float
    uncertain: bool
    intent_scores: dict[str, float]
    filters: dict[str, Any]
    sql: str
    parameters: list[Any]


# ---------------------------------------------------------
# Cache statistics
# ---------------------------------------------------------

class CacheStatsResponse(BaseModel):
    """Information about the in-memory response cache."""

    entries: int
    hits: int
    misses: int
    ttl_seconds: int
