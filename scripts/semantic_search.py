"""Build, save, load, and search a FAISS semantic index."""

from pathlib import Path

import faiss
import pandas as pd
from sentence_transformers import SentenceTransformer


class SemanticSearcher:
    def __init__(self):
        """Load the sentence-embedding model."""
        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        self.index = None
        self.listings = None

    def build_index(self, remarks_list):
        """Create embeddings and build a FAISS index."""
        if not remarks_list:
            raise ValueError(
                "The remarks list cannot be empty."
            )

        print(
            f"Encoding {len(remarks_list)} listings..."
        )

        embeddings = self.model.encode(
            remarks_list,
            convert_to_numpy=True,
            show_progress_bar=True,
        ).astype("float32")

        # Normalize embeddings so inner product measures
        # cosine similarity.
        faiss.normalize_L2(embeddings)

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings)

        self.listings = list(remarks_list)

    def save_index(
        self,
        index_path,
        listings_path=None,
    ):
        """Save the FAISS index and optional listing data."""
        if self.index is None:
            raise ValueError(
                "Build an index before saving it."
            )

        index_path = Path(index_path)
        index_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        faiss.write_index(
            self.index,
            str(index_path),
        )

        if listings_path is not None:
            if self.listings is None:
                raise ValueError(
                    "No listing data is available to save."
                )

            listings_path = Path(listings_path)
            listings_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            if isinstance(
                self.listings,
                pd.DataFrame,
            ):
                listings_df = self.listings
            else:
                listings_df = pd.DataFrame({
                    "cleaned_remarks":
                        self.listings
                })

            listings_df.to_csv(
                listings_path,
                index=False,
            )

    def load_index(
        self,
        index_path,
        listings_path,
    ):
        """Load a saved FAISS index and listing metadata."""
        index_path = Path(index_path)
        listings_path = Path(listings_path)

        if not index_path.exists():
            raise FileNotFoundError(
                f"Index not found: {index_path}"
            )

        if not listings_path.exists():
            raise FileNotFoundError(
                f"Listings not found: {listings_path}"
            )

        self.index = faiss.read_index(
            str(index_path)
        )

        self.listings = pd.read_csv(
            listings_path
        )

        if self.index.ntotal != len(
            self.listings
        ):
            raise ValueError(
                "The FAISS index and listing data "
                "contain different numbers of listings."
            )

    def search(self, query, top_k=10):
        """Return listings semantically similar to a query."""
        if self.index is None:
            raise ValueError(
                "Build or load the index before searching."
            )

        if self.listings is None:
            raise ValueError(
                "No listing data is available."
            )

        if not isinstance(query, str):
            raise TypeError(
                "The query must be a string."
            )

        if not query.strip():
            raise ValueError(
                "The query cannot be empty."
            )

        if not isinstance(top_k, int):
            raise TypeError(
                "top_k must be an integer."
            )

        if top_k <= 0:
            raise ValueError(
                "top_k must be greater than zero."
            )

        # Do not request more results than exist.
        top_k = min(
            top_k,
            self.index.ntotal,
        )

        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
        ).astype("float32")

        faiss.normalize_L2(query_embedding)

        scores, indices = self.index.search(
            query_embedding,
            top_k,
        )

        results = []

        for rank, index_position in enumerate(
            indices[0],
            start=1,
        ):
            if index_position == -1:
                continue

            if isinstance(
                self.listings,
                pd.DataFrame,
            ):
                listing = (
                    self.listings
                    .iloc[index_position]
                    .to_dict()
                )
            else:
                listing = {
                    "cleaned_remarks":
                        self.listings[index_position]
                }

            listing["rank"] = rank
            listing["score"] = float(
                scores[0][rank - 1]
            )

            results.append(listing)

        return results