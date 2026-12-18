"""Week 11 Streamlit product integration demo."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]

LISTINGS_FILE = (
    ROOT
    / "data"
    / "processed"
    / "listing_sample_cleaned.csv"
)

SIGNALS_FILE = (
    ROOT
    / "data"
    / "processed"
    / "listing_signals.jsonl"
)

DEFAULT_API = "http://127.0.0.1:8000"

STOPWORDS = {
    "a",
    "an",
    "and",
    "at",
    "for",
    "in",
    "me",
    "of",
    "on",
    "show",
    "the",
    "to",
    "under",
    "with",
}


st.set_page_config(
    page_title="Real Estate Intelligent Search",
    page_icon="🏠",
    layout="wide",
)


def is_missing(value: Any) -> bool:
    """Return True when a scalar value is missing."""
    if value is None:
        return True

    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def python_value(value: Any) -> Any:
    """Convert pandas and NumPy values into JSON-safe values."""
    if is_missing(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


def normalize_listing_id(value: Any) -> str:
    """Normalize listing IDs for reliable dictionary lookup."""
    if is_missing(value):
        return ""

    text = str(value).strip()

    if text.endswith(".0"):
        text = text[:-2]

    return text


def number_value(value: Any) -> float | None:
    """Convert a value to a float when possible."""
    if is_missing(value):
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def text_value(value: Any) -> str:
    """Convert a value to clean display text."""
    if is_missing(value):
        return ""

    return str(value).strip()


@st.cache_data
def load_listings() -> pd.DataFrame:
    """Load the structured Week 1 listing sample."""
    return pd.read_csv(LISTINGS_FILE)


@st.cache_data
def load_signals() -> dict[str, dict[str, Any]]:
    """Load the Week 6 listing signals by listing ID."""
    signals = {}

    if not SIGNALS_FILE.exists():
        return signals

    with open(SIGNALS_FILE, encoding="utf-8") as file:
        for line in file:
            if line.strip():
                record = json.loads(line)
                listing_id = normalize_listing_id(
                    record.get("listing_id")
                )
                signals[listing_id] = record

    return signals


def canonical_listing(record: dict[str, Any]) -> dict[str, Any]:
    """Convert a dataframe record into consistent listing fields."""
    remarks = record.get("cleaned_remarks")

    if is_missing(remarks) or not str(remarks).strip():
        remarks = record.get("remarks", "")

    return {
        "listing_id": python_value(
            record.get(
                "L_ListingID",
                record.get("listing_id"),
            )
        ),
        "city": text_value(
            record.get(
                "L_City",
                record.get("city"),
            )
        ),
        "address": text_value(
            record.get(
                "L_Address",
                record.get("address"),
            )
        ),
        "beds": number_value(
            record.get(
                "beds",
                record.get("bedrooms"),
            )
        ),
        "baths": number_value(
            record.get(
                "baths",
                record.get("bathrooms"),
            )
        ),
        "price": number_value(record.get("price")),
        "remarks": text_value(remarks),
    }


@st.cache_data
def build_listing_lookup(
    dataframe: pd.DataFrame,
) -> dict[str, dict[str, Any]]:
    """Index structured listing records by listing ID."""
    lookup = {}

    for _, row in dataframe.iterrows():
        record = canonical_listing(row.to_dict())

        listing_id = normalize_listing_id(
            record["listing_id"]
        )

        if listing_id:
            lookup[listing_id] = record

    return lookup


def amenity_terms(items: Any) -> list[str]:
    """Normalize parser amenity values into strings."""
    if not isinstance(items, list):
        return []

    terms = []

    for item in items:
        if isinstance(item, dict):
            item = item.get("term")

        term = text_value(item).lower()

        if term:
            terms.append(term)

    return terms


def matches_filters(
    listing: dict[str, Any],
    filters: dict[str, Any],
) -> bool:
    """Check whether a listing satisfies parsed query filters."""
    city = text_value(
        listing.get("city")
    ).casefold()

    requested_cities = []

    if filters.get("city"):
        requested_cities.append(
            text_value(filters["city"]).casefold()
        )

    for requested_city in filters.get("cities", []):
        requested_cities.append(
            text_value(requested_city).casefold()
        )

    requested_cities = [
        value
        for value in requested_cities
        if value
    ]

    if requested_cities and city not in requested_cities:
        return False

    beds = number_value(listing.get("beds"))
    baths = number_value(listing.get("baths"))
    price = number_value(listing.get("price"))

    bedrooms = number_value(filters.get("bedrooms"))

    if bedrooms is not None:
        if beds is None or beds != bedrooms:
            return False

    bedrooms_min = number_value(
        filters.get("bedrooms_min")
    )

    if bedrooms_min is not None:
        if beds is None or beds < bedrooms_min:
            return False

    bedrooms_max = number_value(
        filters.get("bedrooms_max")
    )

    if bedrooms_max is not None:
        if beds is None or beds > bedrooms_max:
            return False

    bathrooms = number_value(filters.get("bathrooms"))

    if bathrooms is not None:
        if baths is None or baths != bathrooms:
            return False

    bathrooms_min = number_value(
        filters.get("bathrooms_min")
    )

    if bathrooms_min is not None:
        if baths is None or baths < bathrooms_min:
            return False

    bathrooms_max = number_value(
        filters.get("bathrooms_max")
    )

    if bathrooms_max is not None:
        if baths is None or baths > bathrooms_max:
            return False

    price_min = number_value(filters.get("price_min"))

    if price_min is not None:
        if price is None or price < price_min:
            return False

    price_max = number_value(filters.get("price_max"))

    if price_max is not None:
        if price is None or price > price_max:
            return False

    searchable_text = " ".join(
        [
            text_value(listing.get("remarks")),
            text_value(listing.get("address")),
            text_value(listing.get("city")),
        ]
    ).casefold()

    for amenity in amenity_terms(
        filters.get("amenities", [])
    ):
        if amenity.casefold() not in searchable_text:
            return False

    for amenity in amenity_terms(
        filters.get("excluded_amenities", [])
    ):
        if amenity.casefold() in searchable_text:
            return False

    return True


def enrich_semantic_result(
    result: dict[str, Any],
    lookup: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Attach structured listing values to an API result."""
    listing_id = normalize_listing_id(
        result.get("listing_id")
    )

    structured = lookup.get(listing_id, {})

    remarks = structured.get(
        "remarks",
        result.get("remarks", ""),
    )

    return {
        "listing_id": structured.get(
            "listing_id",
            result.get("listing_id"),
        ),
        "city": structured.get(
            "city",
            result.get("city", ""),
        ),
        "address": structured.get(
            "address",
            result.get("address", ""),
        ),
        "beds": structured.get("beds"),
        "baths": structured.get("baths"),
        "price": structured.get("price"),
        "remarks": text_value(remarks),
        "score": float(result.get("score", 0)),
    }


def filter_semantic_results(
    results: list[dict[str, Any]],
    filters: dict[str, Any],
    lookup: dict[str, dict[str, Any]],
    limit: int,
) -> list[dict[str, Any]]:
    """Enrich and filter semantic results."""
    filtered = []

    for result in results:
        listing = enrich_semantic_result(
            result,
            lookup,
        )

        if matches_filters(listing, filters):
            filtered.append(listing)

        if len(filtered) >= limit:
            break

    return filtered


def keyword_tokens(query: str) -> list[str]:
    """Extract useful exact-match keyword tokens."""
    tokens = re.findall(
        r"[a-z0-9]+",
        query.lower(),
    )

    return [
        token
        for token in tokens
        if token not in STOPWORDS
    ]


def keyword_search(
    query: str,
    dataframe: pd.DataFrame,
    filters: dict[str, Any],
    top_k: int,
) -> list[dict[str, Any]]:
    """Run a simple filtered keyword search."""
    tokens = keyword_tokens(query)
    ranked = []

    for _, row in dataframe.iterrows():
        listing = canonical_listing(row.to_dict())

        if not matches_filters(listing, filters):
            continue

        searchable_text = " ".join(
            [
                listing["remarks"],
                listing["address"],
                listing["city"],
            ]
        ).lower()

        score = sum(
            searchable_text.count(token)
            for token in tokens
        )

        result = dict(listing)
        result["keyword_score"] = score
        ranked.append(result)

    ranked.sort(
        key=lambda item: item["keyword_score"],
        reverse=True,
    )

    return ranked[:top_k]


def format_count(value: Any) -> str:
    """Format bedroom and bathroom counts."""
    number = number_value(value)

    if number is None:
        return "Unknown"

    if number.is_integer():
        return str(int(number))

    return str(number)


def format_price(value: Any) -> str:
    """Format a listing price."""
    number = number_value(value)

    if number is None:
        return "Price unavailable"

    return f"${number:,.0f}"


@st.cache_data(
    ttl=3600,
    show_spinner=False,
)
def request_summary(
    api_base: str,
    listing_id: Any,
    city: str,
    address: str,
    beds: Any,
    baths: Any,
    price: Any,
    remarks: str,
    signals: dict[str, Any] | None = None,
) -> str:
    """Request a generated summary from the Week 10 API."""
    listing = {
        "L_ListingID": listing_id,
        "L_City": city,
        "L_Address": address,
        "beds": beds,
        "baths": baths,
        "price": price,
        "remarks": remarks,
        "cleaned_remarks": remarks,
    }

    try:
        response = requests.post(
            f"{api_base}/summarize",
            json={
                "listing": listing,
                "signals": signals or {},
            },
            timeout=60,
        )

        response.raise_for_status()

        return response.json().get(
            "summary",
            "Summary unavailable.",
        )

    except requests.RequestException:
        return "Summary unavailable."


def render_listing_details(
    listing: dict[str, Any],
) -> None:
    """Display the structured values for one listing."""
    detail_columns = st.columns(3)

    with detail_columns[0]:
        st.write(
            f"**Beds:** "
            f"{format_count(listing.get('beds'))}"
        )

    with detail_columns[1]:
        st.write(
            f"**Baths:** "
            f"{format_count(listing.get('baths'))}"
        )

    with detail_columns[2]:
        st.write(
            f"**Price:** "
            f"{format_price(listing.get('price'))}"
        )


def initialize_state() -> None:
    """Create session metrics and result state."""
    defaults = {
        "query_count": 0,
        "total_latency": 0.0,
        "ratings": 0,
        "helpful_ratings": 0,
        "last_search": None,
        "search_error": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize_state()

listings_df = load_listings()
listing_lookup = build_listing_lookup(listings_df)
listing_signals = load_signals()


with st.sidebar:
    st.header("Settings")

    top_k = st.slider(
        "Number of results",
        min_value=1,
        max_value=10,
        value=3,
    )

    generate_summaries = st.checkbox(
        "Generate listing summaries",
        value=True,
    )

    api_base = st.text_input(
        "API address",
        value=DEFAULT_API,
    ).rstrip("/")

    try:
        health_response = requests.get(
            f"{api_base}/health",
            timeout=3,
        )

        health_response.raise_for_status()

        st.success("Week 10 API is connected.")

    except requests.RequestException:
        st.error(
            "The Week 10 API is not reachable."
        )

    st.divider()
    st.header("Session Metrics")

    query_count = st.session_state.query_count

    if query_count:
        average_latency = (
            st.session_state.total_latency
            / query_count
        )
    else:
        average_latency = 0.0

    if st.session_state.ratings:
        helpful_rate = (
            st.session_state.helpful_ratings
            / st.session_state.ratings
            * 100
        )

        helpful_text = f"{helpful_rate:.0f}%"
    else:
        helpful_text = "No ratings"

    metric_columns = st.columns(3)

    metric_columns[0].metric(
        "Queries submitted",
        query_count,
    )

    metric_columns[1].metric(
        "Average API latency",
        f"{average_latency:.1f} ms",
    )

    metric_columns[2].metric(
        "Helpful-result rate",
        helpful_text,
    )

    st.caption(
        "These metrics cover only the current "
        "Streamlit session."
    )


st.title("🏠 Real Estate Intelligent Search")

st.write(
    "Search listings with natural language and compare "
    "semantic NLP retrieval against a basic "
    "keyword-only search."
)

query = st.text_input(
    "What are you looking for?",
    value=(
        "3 bedroom home in Irvine"
    ),
)

search_clicked = st.button(
    "Search listings",
    type="primary",
)


if search_clicked:
    if not query.strip():
        st.warning("Enter a search query.")

    else:
        with st.spinner(
            "Searching and applying filters..."
        ):
            started = time.perf_counter()

            try:
                response = requests.post(
                    f"{api_base}/search",
                    json={
                        "query": query.strip(),

                        # Request extra candidates because
                        # filtering happens after semantic ranking.
                        "top_k": 50,
                    },
                    timeout=120,
                )

                response.raise_for_status()
                payload = response.json()

                latency_ms = (
                    time.perf_counter() - started
                ) * 1000

                filters = payload.get("filters", {})

                semantic_results = (
                    filter_semantic_results(
                        results=payload.get(
                            "results",
                            [],
                        ),
                        filters=filters,
                        lookup=listing_lookup,
                        limit=top_k,
                    )
                )

                keyword_results = keyword_search(
                    query=query.strip(),
                    dataframe=listings_df,
                    filters=filters,
                    top_k=top_k,
                )

                st.session_state.last_search = {
                    "query": query.strip(),
                    "filters": filters,
                    "semantic_results": semantic_results,
                    "keyword_results": keyword_results,
                    "latency_ms": latency_ms,
                    "cached": bool(
                        payload.get("cached", False)
                    ),
                }

                st.session_state.query_count += 1
                st.session_state.total_latency += latency_ms
                st.session_state.search_error = None

            except requests.RequestException as error:
                st.session_state.search_error = str(error)

            st.rerun()


if st.session_state.search_error:
    st.error(
        "Search request failed: "
        f"{st.session_state.search_error}"
    )


search = st.session_state.last_search

if search:
    st.header("Query Understanding")

    st.write(
        f"**Query:** {search['query']}"
    )

    result_metrics = st.columns(3)

    result_metrics[0].metric(
        "Filtered semantic results",
        len(search["semantic_results"]),
    )

    result_metrics[1].metric(
        "API latency",
        f"{search['latency_ms']:.1f} ms",
    )

    cache_status = (
        "Cached"
        if search["cached"]
        else "Fresh search"
    )

    result_metrics[2].metric(
        "Response cache",
        cache_status,
    )

    with st.expander(
        "View parsed query filters",
        expanded=True,
    ):
        st.json(search["filters"])

    st.header(
        "Semantic Search vs Keyword Search"
    )

    semantic_column, keyword_column = st.columns(2)

    with semantic_column:
        st.subheader("Semantic NLP Search")

        st.caption(
            "Ranks candidates by similarity in meaning, "
            "then applies the parsed structured filters."
        )

        semantic_results = search[
            "semantic_results"
        ]

        if not semantic_results:
            st.warning(
                "No semantic candidates matched all "
                "parsed filters."
            )

        for position, listing in enumerate(
            semantic_results,
            start=1,
        ):
            address = (
                listing["address"]
                or "Address unavailable"
            )

            st.markdown(
                f"### {position}. {address}"
            )

            st.write(
                f"**City:** {listing['city'] or 'Unknown'}"
            )

            st.write(
                f"**Listing ID:** "
                f"{listing['listing_id']}"
            )

            st.write(
                f"**Similarity:** "
                f"{listing['score']:.3f}"
            )

            render_listing_details(listing)

            if generate_summaries:
                summary = request_summary(
                    api_base=api_base,
                    listing_id=listing["listing_id"],
                    city=listing["city"],
                    address=listing["address"],
                    beds=listing["beds"],
                    baths=listing["baths"],
                    price=listing["price"],
                    remarks=listing["remarks"],
                    signals=listing_signals.get(
                        normalize_listing_id(
                            listing["listing_id"]
                        )
                    ),
                )

                st.write("**Generated summary:**")
                st.write(summary)

            with st.expander(
                "View original remarks"
            ):
                st.write(listing["remarks"])

            st.divider()

    with keyword_column:
        st.subheader("Keyword-Only Search")

        st.caption(
            "Applies the same filters, then ranks by "
            "exact keyword frequency."
        )

        keyword_results = search[
            "keyword_results"
        ]

        if not keyword_results:
            st.warning(
                "No keyword results matched all "
                "parsed filters."
            )

        for position, listing in enumerate(
            keyword_results,
            start=1,
        ):
            address = (
                listing["address"]
                or "Address unavailable"
            )

            st.markdown(
                f"### {position}. {address}"
            )

            st.write(
                f"**City:** {listing['city'] or 'Unknown'}"
            )

            st.write(
                f"**Listing ID:** "
                f"{listing['listing_id']}"
            )

            st.write(
                f"**Keyword score:** "
                f"{listing['keyword_score']}"
            )

            render_listing_details(listing)

            with st.expander(
                "View original remarks"
            ):
                st.write(listing["remarks"])

            st.divider()

    st.header("Was this search useful?")

    feedback_columns = st.columns(2)

    with feedback_columns[0]:
        if st.button(
            "👍 Helpful",
            key=(
                f"helpful-"
                f"{st.session_state.query_count}"
            ),
        ):
            st.session_state.ratings += 1
            st.session_state.helpful_ratings += 1
            st.rerun()

    with feedback_columns[1]:
        if st.button(
            "👎 Not helpful",
            key=(
                f"not-helpful-"
                f"{st.session_state.query_count}"
            ),
        ):
            st.session_state.ratings += 1
            st.rerun()