"""Generate Week 8 summaries and an evaluation template."""

import json
from pathlib import Path

import pandas as pd

from scripts.listing_summarizer import ListingSummarizer


def normalize_id(value):
    """Convert listing IDs to consistent strings."""
    text = str(value)

    if text.endswith(".0"):
        text = text[:-2]

    return text


def load_signals(file_path):
    """Load Week 6 signals and organize them by listing ID."""
    signals_by_id = {}

    with open(
        file_path,
        encoding="utf-8",
    ) as file:
        for line in file:
            record = json.loads(line)

            listing_id = normalize_id(
                record["listing_id"]
            )

            signals_by_id[listing_id] = record

    return signals_by_id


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

    summaries_file = (
        project_root
        / "data"
        / "processed"
        / "listing_summaries.csv"
    )

    evaluation_file = (
        project_root
        / "data"
        / "processed"
        / "week8_evaluation.csv"
    )

    listings = pd.read_csv(listings_file)
    signals_by_id = load_signals(signals_file)

    summarizer = ListingSummarizer()
    summary_records = []
    missing_signals = 0

    for _, row in listings.iterrows():
        listing = row.to_dict()

        listing_id = normalize_id(
            listing["L_ListingID"]
        )

        signals = signals_by_id.get(
            listing_id,
            {},
        )

        if not signals:
            missing_signals += 1

        summary = summarizer.summarize_listing(
            listing,
            signals,
        )

        summary_records.append(
            {
                "listing_id": listing_id,
                "city": listing.get("L_City"),
                "beds": listing.get("beds"),
                "baths": listing.get("baths"),
                "price": listing.get("price"),
                "remarks": listing.get(
                    "cleaned_remarks",
                    listing.get("remarks", ""),
                ),
                "generated_summary": summary,
            }
        )

    summaries = pd.DataFrame(summary_records)
    summaries.to_csv(
        summaries_file,
        index=False,
    )

    print("WEEK 8 SUMMARY GENERATION")
    print("Listings processed:", len(summaries))
    print("Missing signals:", missing_signals)
    print("Empty summaries:", (
        summaries["generated_summary"]
        .fillna("")
        .str.strip()
        .eq("")
        .sum()
    ))
    print("\nSaved summaries to:")
    print(summaries_file)

    # Create the 20-row human evaluation file once.
    # Do not overwrite it later after teammates add ratings.
    if not evaluation_file.exists():
        evaluation = summaries.sample(
            n=20,
            random_state=42,
        ).copy()

        evaluation = evaluation[
            [
                "listing_id",
                "city",
                "beds",
                "baths",
                "price",
                "remarks",
                "generated_summary",
            ]
        ]

        evaluation["reference_summary"] = ""
        evaluation["reviewer"] = ""
        evaluation["accuracy_rating"] = ""
        evaluation["coverage_rating"] = ""
        evaluation["readability_rating"] = ""
        evaluation["notes"] = ""

        evaluation.to_csv(
            evaluation_file,
            index=False,
        )

        print("\nCreated evaluation template:")
        print(evaluation_file)
    else:
        print("\nEvaluation template already exists.")
        print("It was not overwritten:")
        print(evaluation_file)


if __name__ == "__main__":
    main()
