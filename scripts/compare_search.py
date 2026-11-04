"""Compare semantic search with BM25 keyword search."""

import re
from pathlib import Path

import pandas as pd
from rank_bm25 import BM25Okapi

from scripts.semantic_search import SemanticSearcher


def tokenize(text):
    """Convert text into lowercase search tokens."""
    return re.findall(
        r"\b[a-z0-9]+\b",
        str(text).lower(),
    )


class BM25Searcher:
    def __init__(self, listings):
        """Build a BM25 index from listing remarks."""
        self.listings = listings.reset_index(
            drop=True
        )

        self.tokenized_listings = [
            tokenize(remark)
            for remark in self.listings[
                "cleaned_remarks"
            ].fillna("")
        ]

        self.index = BM25Okapi(
            self.tokenized_listings
        )

    def search(self, query, top_k=10):
        """Return the highest-scoring BM25 listings."""
        if not isinstance(query, str):
            raise TypeError(
                "The query must be a string."
            )

        if not query.strip():
            raise ValueError(
                "The query cannot be empty."
            )

        if top_k <= 0:
            raise ValueError(
                "top_k must be greater than zero."
            )

        query_tokens = tokenize(query)

        scores = self.index.get_scores(
            query_tokens
        )

        top_indices = scores.argsort()[::-1][
            :top_k
        ]

        results = []

        for rank, index_position in enumerate(
            top_indices,
            start=1,
        ):
            listing = (
                self.listings
                .iloc[index_position]
                .to_dict()
            )

            listing["rank"] = rank
            listing["score"] = float(
                scores[index_position]
            )

            results.append(listing)

        return results


def print_results(method, results):
    """Print shortened search results."""
    print(f"\n{method.upper()} RESULTS")

    for result in results:
        print(
            f"\nRank: {result['rank']}"
        )
        print(
            f"Score: {result['score']:.4f}"
        )
        print(
            f"City: {result['L_City']}"
        )
        print(
            f"Address: {result['L_Address']}"
        )
        print(
            "Remark:",
            result["cleaned_remarks"][:250],
        )


def main():
    project_root = (
        Path(__file__).resolve().parents[1]
    )

    listings_file = (
        project_root
        / "data"
        / "processed"
        / "search_listings.csv"
    )

    index_file = (
        project_root
        / "data"
        / "processed"
        / "listings.faiss"
    )

    listings = pd.read_csv(listings_file)

    semantic_searcher = SemanticSearcher()

    semantic_searcher.load_index(
        index_file,
        listings_file,
    )

    bm25_searcher = BM25Searcher(listings)

    queries = [
        "quiet home surrounded by nature",
        "good home for an elderly relative",
        "space for entertaining outside",
        "walkable area near restaurants",
        "home with hardwood floors",
    ]

    for query in queries:
        print("\n" + "=" * 70)
        print("QUERY:", query)

        semantic_results = (
            semantic_searcher.search(
                query,
                top_k=3,
            )
        )

        bm25_results = bm25_searcher.search(
            query,
            top_k=3,
        )

        print_results(
            "Semantic",
            semantic_results,
        )

        print_results(
            "BM25",
            bm25_results,
        )


if __name__ == "__main__":
    main()
