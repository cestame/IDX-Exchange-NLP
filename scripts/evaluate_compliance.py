"""Evaluate the Week 9 Fair Housing compliance checker."""

import json
from pathlib import Path

import pandas as pd

from scripts.compliance_checker import ComplianceChecker


def safe_divide(numerator, denominator):
    """Return zero when a metric has no denominator."""
    if denominator == 0:
        return 0.0

    return numerator / denominator


def main():
    project_root = Path(__file__).resolve().parents[1]

    input_file = (
        project_root
        / "data"
        / "processed"
        / "week9_compliance_test.csv"
    )

    scored_file = (
        project_root
        / "data"
        / "processed"
        / "week9_compliance_test_scored.csv"
    )

    report_file = (
        project_root
        / "reports"
        / "week9_compliance_metrics.json"
    )

    df = pd.read_csv(input_file)

    checker = ComplianceChecker()
    scored_rows = []

    for _, row in df.iterrows():
        result = checker.check_listing(row["text"])

        # Errors and warnings count as detected concerns.
        # Informational notices do not count as violations.
        detected_violation = (
            result["summary"]["errors"] > 0
            or result["summary"]["warnings"] > 0
        )

        expected_violation = bool(
            row["expected_violation"]
        )

        if expected_violation and detected_violation:
            outcome = "true_positive"

        elif expected_violation and not detected_violation:
            outcome = "false_negative"

        elif not expected_violation and detected_violation:
            outcome = "false_positive"

        else:
            outcome = "true_negative"

        detected_categories = sorted(
            {
                violation["category"]
                for violation in result["violations"]
                if violation["severity"] in {
                    "error",
                    "warning",
                }
            }
        )

        scored_rows.append(
            {
                "example_id": int(row["example_id"]),
                "text": row["text"],
                "expected_violation": (
                    expected_violation
                ),
                "expected_category": (
                    row["expected_category"]
                    if pd.notna(
                        row["expected_category"]
                    )
                    else ""
                ),
                "detected_violation": (
                    detected_violation
                ),
                "detected_categories": (
                    "; ".join(detected_categories)
                ),
                "error_count": (
                    result["summary"]["errors"]
                ),
                "warning_count": (
                    result["summary"]["warnings"]
                ),
                "info_count": (
                    result["summary"]["info"]
                ),
                "outcome": outcome,
            }
        )

    scored = pd.DataFrame(scored_rows)

    true_positives = int(
        (scored["outcome"] == "true_positive").sum()
    )

    false_positives = int(
        (scored["outcome"] == "false_positive").sum()
    )

    false_negatives = int(
        (scored["outcome"] == "false_negative").sum()
    )

    true_negatives = int(
        (scored["outcome"] == "true_negative").sum()
    )

    precision = safe_divide(
        true_positives,
        true_positives + false_positives,
    )

    recall = safe_divide(
        true_positives,
        true_positives + false_negatives,
    )

    accuracy = safe_divide(
        true_positives + true_negatives,
        len(scored),
    )

    f1 = safe_divide(
        2 * precision * recall,
        precision + recall,
    )

    report = {
        "examples_evaluated": int(len(scored)),
        "confusion_matrix": {
            "true_positives": true_positives,
            "false_positives": false_positives,
            "false_negatives": false_negatives,
            "true_negatives": true_negatives,
        },
        "metrics": {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "accuracy": accuracy,
        },
        "targets": {
            "recall_target": 1.0,
            "precision_target": 0.8,
            "recall_target_met": recall == 1.0,
            "precision_target_met": precision > 0.8,
            "all_targets_met": (
                recall == 1.0
                and precision > 0.8
            ),
        },
    }

    scored_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    scored.to_csv(
        scored_file,
        index=False,
    )

    with open(
        report_file,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            report,
            file,
            indent=2,
        )

    print("WEEK 9 COMPLIANCE EVALUATION")
    print("Examples evaluated:", len(scored))

    print("\nCONFUSION MATRIX")
    print("True positives: ", true_positives)
    print("False positives:", false_positives)
    print("False negatives:", false_negatives)
    print("True negatives: ", true_negatives)

    print("\nMETRICS")
    print(f"Precision: {precision:.2%}")
    print(f"Recall:    {recall:.2%}")
    print(f"F1:        {f1:.2%}")
    print(f"Accuracy:  {accuracy:.2%}")

    print("\nTARGETS")
    print(
        "Recall = 100%:",
        report["targets"]["recall_target_met"],
    )
    print(
        "Precision > 80%:",
        report["targets"]["precision_target_met"],
    )
    print(
        "All targets met:",
        report["targets"]["all_targets_met"],
    )

    mistakes = scored[
        scored["outcome"].isin(
            [
                "false_positive",
                "false_negative",
            ]
        )
    ]

    print("\nMISTAKES")

    if mistakes.empty:
        print("None")

    else:
        print(
            mistakes[
                [
                    "example_id",
                    "text",
                    "outcome",
                    "expected_category",
                    "detected_categories",
                ]
            ].to_string(index=False)
        )

    print("\nDetailed results saved to:")
    print(scored_file)

    print("\nReport saved to:")
    print(report_file)


if __name__ == "__main__":
    main()
