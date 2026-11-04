"""Tests for Week 5 semantic search."""

from pathlib import Path

import pytest

from scripts.semantic_search import SemanticSearcher


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INDEX_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "listings.faiss"
)

LISTINGS_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "search_listings.csv"
)


@pytest.fixture(scope="module")
def searcher():
    """Load the model and saved index once."""
    semantic_searcher = SemanticSearcher()

    semantic_searcher.load_index(
        INDEX_FILE,
        LISTINGS_FILE,
    )

    return semantic_searcher


def test_index_file_exists():
    assert INDEX_FILE.exists()


def test_listings_file_exists():
    assert LISTINGS_FILE.exists()


def test_index_has_listings(searcher):
    assert searcher.index.ntotal > 0


def test_embedding_dimension(searcher):
    assert searcher.index.d == 384


def test_index_and_metadata_match(searcher):
    assert searcher.index.ntotal == len(
        searcher.listings
    )


def test_search_returns_results(searcher):
    results = searcher.search(
        "home with a swimming pool",
        top_k=5,
    )

    assert len(results) == 5


def test_result_is_dictionary(searcher):
    result = searcher.search(
        "quiet home",
        top_k=1,
    )[0]

    assert isinstance(result, dict)


def test_result_contains_rank(searcher):
    result = searcher.search(
        "quiet home",
        top_k=1,
    )[0]

    assert "rank" in result


def test_result_contains_score(searcher):
    result = searcher.search(
        "quiet home",
        top_k=1,
    )[0]

    assert "score" in result


def test_result_contains_remark(searcher):
    result = searcher.search(
        "quiet home",
        top_k=1,
    )[0]

    assert "cleaned_remarks" in result


def test_rank_starts_at_one(searcher):
    result = searcher.search(
        "updated kitchen",
        top_k=1,
    )[0]

    assert result["rank"] == 1


def test_scores_are_floats(searcher):
    results = searcher.search(
        "mountain home",
        top_k=3,
    )

    assert all(
        isinstance(result["score"], float)
        for result in results
    )


def test_results_have_correct_ranks(searcher):
    results = searcher.search(
        "home office",
        top_k=5,
    )

    ranks = [
        result["rank"]
        for result in results
    ]

    assert ranks == [1, 2, 3, 4, 5]


def test_top_k_one(searcher):
    results = searcher.search(
        "large backyard",
        top_k=1,
    )

    assert len(results) == 1


def test_top_k_ten(searcher):
    results = searcher.search(
        "modern kitchen",
        top_k=10,
    )

    assert len(results) == 10


def test_empty_query_rejected(searcher):
    with pytest.raises(ValueError):
        searcher.search("", top_k=5)


def test_whitespace_query_rejected(searcher):
    with pytest.raises(ValueError):
        searcher.search("   ", top_k=5)


def test_non_string_query_rejected(searcher):
    with pytest.raises(TypeError):
        searcher.search(123, top_k=5)


def test_zero_top_k_rejected(searcher):
    with pytest.raises(ValueError):
        searcher.search(
            "pool",
            top_k=0,
        )


def test_negative_top_k_rejected(searcher):
    with pytest.raises(ValueError):
        searcher.search(
            "pool",
            top_k=-1,
        )


def test_non_integer_top_k_rejected(searcher):
    with pytest.raises(TypeError):
        searcher.search(
            "pool",
            top_k="five",
        )


def test_search_before_index_rejected():
    empty_searcher = SemanticSearcher()

    with pytest.raises(ValueError):
        empty_searcher.search(
            "home with a pool",
            top_k=5,
        )


def test_larger_top_k_is_supported(searcher):
    results = searcher.search(
        "family home",
        top_k=20,
    )

    assert len(results) == 20


def test_result_contains_listing_id(searcher):
    result = searcher.search(
        "updated kitchen",
        top_k=1,
    )[0]

    assert "L_ListingID" in result


def test_result_contains_city(searcher):
    result = searcher.search(
        "home near nature",
        top_k=1,
    )[0]

    assert "L_City" in result

