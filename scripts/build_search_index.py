"""Build and save the Week 5 semantic-search index."""

from pathlib import Path

import faiss
import pandas as pd

from scripts.semantic_search import SemanticSearcher


def main():
    project_root = Path(__file__).resolve().parents[1]

    input_file = (
        project_root
        / "data"
        / "processed"
        / "listing_sample_cleaned.csv"
    )

    index_file = (
        project_root
        / "data"
        / "processed"
        / "listings.faiss"
    )

    metadata_file = (
        project_root
        / "data"
        / "processed"
        / "search_listings.csv"
    )

    # Load the cleaned Week 2 dataset.
    df = pd.read_csv(input_file)

    # Replace missing remarks and convert the column to a list.
    remarks = (
        df["cleaned_remarks"]
        .fillna("")
        .astype(str)
        .tolist()
    )

    # Create embeddings and build the FAISS index.
    searcher = SemanticSearcher()
    searcher.build_index(remarks)

    # Save the index so it can be reused later.
    faiss.write_index(searcher.index, str(index_file))

    # Save listing information in the same row order.
    metadata_columns = [
        "L_ListingID",
        "L_Address",
        "L_City",
        "cleaned_remarks",
    ]

    df[metadata_columns].to_csv(
        metadata_file,
        index=False,
    )

    print("Listings indexed:", searcher.index.ntotal)
    print("Embedding dimensions:", searcher.index.d)
    print("FAISS index saved to:", index_file)
    print("Listing metadata saved to:", metadata_file)


if __name__ == "__main__":
    main()