"""Evaluate structured signal extraction accuracy."""

import json
from pathlib import Path

import pandas as pd


def values_match(actual, predicted):
    """Compare numeric values while handling missing data."""
    if pd.isna(actual):
        return predicted is None

    if predicted is None:
        return False

    try:
        return float(actual) == float(predicted)
    except (TypeError, ValueError):
        return str(actual).strip() == str(
            predicted
        ).strip()


def calculate_accuracy(actual_values, predicted_values):
    """Calculate exact-match accuracy."""
    correct = 0
    total = 0

    for actual, predicted in zip(
        actual_values,
        predicted_values,
    ):
        total += 1

        if values_match(actual, predicted):
            correct += 1

    accuracy = (
        correct / total
        if total > 0
        else 0
    )

    return {
        "correct": correct,
        "total": total,
        "accuracy": accuracy,
    }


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

    report_file = (
        project_root
        / "reports"
        / "week6_structured_accuracy.json"
    )

    report_file.parent.mkdir(
        parents=True,
        exist_ok=True,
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
            "The listing and signal files "
            "contain different row counts."
        )

    predicted_bedrooms = [
        record["entities"]["bedrooms"]
        for record in signals
    ]

    predicted_bathrooms = [
        record["entities"]["bathrooms"]
        for record in signals
    ]

    predicted_prices = [
        record["entities"]["price"]
        for record in signals
    ]

    results = {
        "bedrooms": calculate_accuracy(
            listings["beds"],
            predicted_bedrooms,
        ),
        "bathrooms": calculate_accuracy(
            listings["baths"],
            predicted_bathrooms,
        ),
        "price": calculate_accuracy(
            listings["price"],
            predicted_prices,
        ),
    }

    total_correct = sum(
        result["correct"]
        for result in results.values()
    )

    total_comparisons = sum(
        result["total"]
        for result in results.values()
    )

    overall_accuracy = (
        total_correct / total_comparisons
    )

    results["overall"] = {
        "correct": total_correct,
        "total": total_comparisons,
        "accuracy": overall_accuracy,
        "meets_90_percent_target": (
            overall_accuracy >= 0.90
        ),
    }

    with open(
        report_file,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            results,
            file,
            indent=2,
        )

    for field in [
        "bedrooms",
        "bathrooms",
        "price",
    ]:
        result = results[field]

        print(f"\n{field.upper()}")
        print("Correct:", result["correct"])
        print("Total:", result["total"])
        print(
            f"Accuracy: "
            f"{result['accuracy']:.2%}"
        )

    print("\nOVERALL")
    print("Correct:", total_correct)
    print("Total:", total_comparisons)
    print(
        f"Accuracy: {overall_accuracy:.2%}"
    )
    print(
        "Meets 90% target:",
        results["overall"][
            "meets_90_percent_target"
        ],
    )

    print("\nReport saved to:")
    print(report_file)


if __name__ == "__main__":
    main()
