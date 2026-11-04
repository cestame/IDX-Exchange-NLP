"""Create a manual evaluation for free-text signals."""

import json
from pathlib import Path

import pandas as pd


def join_amenities(amenities):
    """Convert amenity objects into readable text."""
    return " | ".join(
        item["term"]
        for item in amenities
    )


def join_keywords(keywords):
    """Convert a keyword list into readable text."""
    return " | ".join(keywords)


def main():
    project_root = Path(__file__).resolve().parents[1]

    listings_file = (
        project_root
        / "data"
        / "processed"
        / "listing_sample_cleaned.csv"
    )

    signals_file = (
        project_root
        / "data"
        / "processed"
        / "listing_signals.jsonl"
    )

    output_file = (
        project_root
        / "data"
        / "processed"
        / "week6_signal_evaluation.csv"
    )

    listings = pd.read_csv(listings_file)

    signals = []

    with open(
        signals_file,
        encoding="utf-8",
    ) as file:
        for line in file:
            signals.append(
                json.loads(line)
            )

    if len(listings) != len(signals):
        raise ValueError(
            "Listings and signals have "
            "different row counts."
        )

    # Sample 50 row positions reproducibly.
    sampled_positions = (
        listings
        .sample(
            n=50,
            random_state=42,
        )
        .index
        .tolist()
    )

    evaluation_rows = []

    for position in sampled_positions:
        listing = listings.iloc[position]
        signal = signals[position]

        evaluation_rows.append({
            "listing_id": listing[
                "L_ListingID"
            ],
            "remarks": listing[
                "cleaned_remarks"
            ],
            "predicted_amenities":
                join_amenities(
                    signal["amenities"]
                ),
            "amenities_correct": "",
            "predicted_condition":
                join_keywords(
                    signal["keywords"][
                        "condition"
                    ]
                ),
            "condition_correct": "",
            "predicted_financing":
                join_keywords(
                    signal["keywords"][
                        "financing"
                    ]
                ),
            "financing_correct": "",
            "predicted_location":
                join_keywords(
                    signal["keywords"][
                        "location"
                    ]
                ),
            "location_correct": "",
            "notes": "",
        })

    evaluation = pd.DataFrame(
        evaluation_rows
    )

    evaluation.to_csv(
        output_file,
        index=False,
    )

    print(
        "Evaluation rows:",
        len(evaluation),
    )
    print(
        "Category judgments required:",
        len(evaluation) * 4,
    )
    print("Saved to:", output_file)


if __name__ == "__main__":
    main()
