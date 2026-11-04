"""Create 50 query-result pairs for relevance evaluation."""

from pathlib import Path

import pandas as pd

from scripts.semantic_search import SemanticSearcher


def main():
    project_root = Path(__file__).resolve().parents[1]

    index_file = (
        project_root
        / "data"
        / "processed"
        / "listings.faiss"
    )

    listings_file = (
        project_root
        / "data"
        / "processed"
        / "search_listings.csv"
    )

    output_file = (
        project_root
        / "data"
        / "processed"
        / "week5_relevance_evaluation.csv"
    )

    queries = [
        "quiet home surrounded by nature",
        "home with space for entertaining outside",
        "condo near restaurants and public transportation",
        "home suitable for multiple generations",
        "house with a private swimming pool",
        "modern home with an updated kitchen",
        "property with mountain views",
        "home with an office for remote work",
        "single-story home for easier mobility",
        "house with plenty of storage space",
    ]

    searcher = SemanticSearcher()

    searcher.load_index(
        index_file,
        listings_file,
    )

    evaluation_rows = []

    for query_id, query in enumerate(
        queries,
        start=1,
    ):
        results = searcher.search(
            query,
            top_k=5,
        )

        for result in results:
            evaluation_rows.append({
                "query_id": query_id,
                "query": query,
                "result_rank": result["rank"],
                "similarity_score": round(
                    result["score"],
                    4,
                ),
                "listing_id": result.get(
                    "L_ListingID",
                    "",
                ),
                "city": result.get(
                    "L_City",
                    "",
                ),
                "address": result.get(
                    "L_Address",
                    "",
                ),
                "result_text": result.get(
                    "cleaned_remarks",
                    "",
                ),
                "relevant": "",
                "notes": "",
            })

    evaluation_df = pd.DataFrame(
        evaluation_rows
    )

    evaluation_df.to_csv(
        output_file,
        index=False,
    )

    print(
        "Evaluation pairs created:",
        len(evaluation_df),
    )
    print("Queries:", len(queries))
    print("Results per query: 5")
    print("Saved to:", output_file)


if __name__ == "__main__":
    main()
