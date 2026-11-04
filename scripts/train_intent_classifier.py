"""Train and evaluate the Week 7 intent classifier."""

import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split

from scripts.query_intent_classifier import QueryIntentClassifier


def main():
    project_root = Path(__file__).resolve().parents[1]

    dataset_file = (
        project_root
        / "data"
        / "processed"
        / "intent_queries.csv"
    )

    model_file = (
        project_root
        / "data"
        / "processed"
        / "query_intent_classifier.joblib"
    )

    report_file = (
        project_root
        / "reports"
        / "week7_intent_accuracy.json"
    )

    df = pd.read_csv(dataset_file)

    queries = df["query"]
    labels = df["intent"]

    (
        training_queries,
        testing_queries,
        training_labels,
        testing_labels,
    ) = train_test_split(
        queries,
        labels,
        test_size=0.20,
        random_state=42,
        stratify=labels,
    )

    classifier = QueryIntentClassifier()

    classifier.train(
        training_queries,
        training_labels,
    )

    predictions = [
        classifier.predict(query)[0]
        for query in testing_queries
    ]

    accuracy = accuracy_score(
        testing_labels,
        predictions,
    )

    labels_in_order = [
        "browsing",
        "researching",
        "high_intent_inquiry",
    ]

    detailed_report = classification_report(
        testing_labels,
        predictions,
        labels=labels_in_order,
        output_dict=True,
        zero_division=0,
    )

    matrix = confusion_matrix(
        testing_labels,
        predictions,
        labels=labels_in_order,
    )

    report = {
        "dataset_rows": int(len(df)),
        "training_rows": int(len(training_queries)),
        "testing_rows": int(len(testing_queries)),
        "accuracy": float(accuracy),
        "target": 0.80,
        "meets_target": bool(accuracy >= 0.80),
        "labels": labels_in_order,
        "confusion_matrix": matrix.tolist(),
        "classification_report": detailed_report,
    }

    report_file.parent.mkdir(
        parents=True,
        exist_ok=True,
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

    classifier.save(model_file)

    print("WEEK 7 INTENT CLASSIFICATION")
    print(f"Dataset rows: {len(df)}")
    print(f"Training rows: {len(training_queries)}")
    print(f"Testing rows: {len(testing_queries)}")
    print(f"Accuracy: {accuracy:.2%}")
    print(f"Meets 80% target: {accuracy >= 0.80}")

    print("\nCLASSIFICATION REPORT")
    print(
        classification_report(
            testing_labels,
            predictions,
            labels=labels_in_order,
            zero_division=0,
        )
    )

    print("CONFUSION MATRIX")
    print("Label order:", labels_in_order)
    print(matrix)

    print("\nModel saved to:")
    print(model_file)

    print("\nReport saved to:")
    print(report_file)


if __name__ == "__main__":
    main()
