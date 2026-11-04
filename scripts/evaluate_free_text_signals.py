"""Evaluate Week 6 free-text signal extraction accuracy."""

import json
from pathlib import Path

import pandas as pd


def main():
    project_root = Path(__file__).resolve().parents[1]

    evaluation_file = (
        project_root
        / "data"
        / "processed"
        / "week6_signal_evaluation.csv"
    )

    report_file = (
        project_root
        / "reports"
        / "week6_free_text_accuracy.json"
    )

    df = pd.read_csv(evaluation_file)

    categories = {
        "amenities": "amenities_correct",
        "condition": "condition_correct",
        "financing": "financing_correct",
        "location": "location_correct",
    }

    report = {}
    total_correct = 0
    total_reviews = 0

    for category, column in categories.items():
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

        labels = (
            df[column]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        valid_labels = labels.isin(["true", "false"])

        if not valid_labels.all():
            missing = int((~valid_labels).sum())
            raise ValueError(
                f"{column} has {missing} missing or invalid labels"
            )

        correct = int(labels.eq("true").sum())
        total = int(len(labels))
        accuracy = correct / total

        report[category] = {
            "correct": correct,
            "total": total,
            "accuracy": accuracy,
        }

        total_correct += correct
        total_reviews += total

        print(f"\n{category.upper()}")
        print(f"Correct: {correct}")
        print(f"Total: {total}")
        print(f"Accuracy: {accuracy:.2%}")

    overall_accuracy = total_correct / total_reviews

    report["overall"] = {
        "correct": total_correct,
        "total": total_reviews,
        "accuracy": overall_accuracy,
        "target": 0.75,
        "meets_target": overall_accuracy >= 0.75,
    }

    report_file.parent.mkdir(parents=True, exist_ok=True)

    with open(report_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    print("\nOVERALL")
    print(f"Correct: {total_correct}")
    print(f"Total: {total_reviews}")
    print(f"Accuracy: {overall_accuracy:.2%}")
    print(
        "Meets 75% target:",
        overall_accuracy >= 0.75,
    )
    print(f"\nReport saved to:\n{report_file}")


if __name__ == "__main__":
    main()
