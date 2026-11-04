"""Extract signals from every processed listing."""

import json
from pathlib import Path

import pandas as pd

from scripts.entity_extractor import EntityExtractor
from scripts.signal_extractor import SignalExtractor


def main():
    project_root = Path(__file__).resolve().parents[1]

    input_file = (
        project_root
        / "data"
        / "processed"
        / "listing_sample_cleaned.csv"
    )

    taxonomy_file = (
        project_root
        / "data"
        / "processed"
        / "taxonomy.json"
    )

    output_file = (
        project_root
        / "data"
        / "processed"
        / "listing_signals.jsonl"
    )

    # Load the processed listings.
    df = pd.read_csv(input_file)

    # Load the Week 1 taxonomy.
    with open(
        taxonomy_file,
        encoding="utf-8",
    ) as file:
        taxonomy = json.load(file)

    # Create the Week 3 and Week 6 extractors.
    entity_extractor = EntityExtractor()

    signal_extractor = SignalExtractor(
        taxonomy,
        entity_extractor,
    )

    processed_count = 0

    with open(
        output_file,
        "w",
        encoding="utf-8",
    ) as output:
        for record in df.to_dict(
            orient="records"
        ):
            signals = (
                signal_extractor.extract_signals(
                    record
                )
            )

            output.write(
                json.dumps(
                    signals,
                    ensure_ascii=False,
                )
                + "\n"
            )

            processed_count += 1

    print("Listings processed:", processed_count)
    print("Signals saved to:", output_file)


if __name__ == "__main__":
    main()
