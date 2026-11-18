"""Evaluate Week 8 listing summaries using ROUGE-L."""

import json
from pathlib import Path

import pandas as pd
from rouge_score import rouge_scorer


def main():
    project_root = Path(__file__).resolve().parents[1]

    evaluation_file = (
        project_root
        / "data"
        / "processed"
        / "week8_evaluation.csv"
    )

    report_file = (
        project_root
        / "reports"
        / "week8_evaluation.json"
    )

    df = pd.read_csv(evaluation_file)

    required_columns = {
        "generated_summary",
        "reference_summary",
    }

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    evaluation_rows = df.dropna(
        subset=[
            "generated_summary",
            "reference_summary",
        ]
    ).copy()

    evaluation_rows = evaluation_rows[
        evaluation_rows["generated_summary"]
        .astype(str)
        .str.strip()
        .ne("")
        &
        evaluation_rows["reference_summary"]
        .astype(str)
        .str.strip()
        .ne("")
    ]

    if evaluation_rows.empty:
        raise ValueError(
            "No completed generated/reference summary pairs found."
        )

    scorer = rouge_scorer.RougeScorer(
        ["rougeL"],
        use_stemmer=True,
    )

    precision_scores = []
    recall_scores = []
    f1_scores = []

    for _, row in evaluation_rows.iterrows():
        scores = scorer.score(
            str(row["reference_summary"]),
            str(row["generated_summary"]),
        )

        rouge_l = scores["rougeL"]

        precision_scores.append(
            rouge_l.precision
        )
        recall_scores.append(
            rouge_l.recall
        )
        f1_scores.append(
            rouge_l.fmeasure
        )

    evaluation_rows["rouge_l_precision"] = (
        precision_scores
    )
    evaluation_rows["rouge_l_recall"] = (
        recall_scores
    )
    evaluation_rows["rouge_l_f1"] = f1_scores

    average_precision = sum(
        precision_scores
    ) / len(precision_scores)

    average_recall = sum(
        recall_scores
    ) / len(recall_scores)

    average_f1 = sum(
        f1_scores
    ) / len(f1_scores)

    report = {
        "evaluated_summaries": int(
            len(evaluation_rows)
        ),
        "rouge_l_precision": float(
            average_precision
        ),
        "rouge_l_recall": float(
            average_recall
        ),
        "rouge_l_f1": float(average_f1),
        "target": 0.4,
        "meets_target": bool(
            average_f1 > 0.4
        ),
    }

    rating_columns = [
        "accuracy_rating",
        "coverage_rating",
        "readability_rating",
    ]

    completed_ratings = {}

    for column in rating_columns:
        if column not in df.columns:
            continue

        numeric_ratings = pd.to_numeric(
            df[column],
            errors="coerce",
        ).dropna()

        completed_ratings[column] = {
            "completed": int(
                len(numeric_ratings)
            ),
            "average": (
                float(numeric_ratings.mean())
                if len(numeric_ratings) > 0
                else None
            ),
        }

    report["human_evaluation"] = completed_ratings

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

    detailed_file = (
        project_root
        / "data"
        / "processed"
        / "week8_evaluation_scored.csv"
    )

    evaluation_rows.to_csv(
        detailed_file,
        index=False,
    )

    print("WEEK 8 ROUGE-L EVALUATION")
    print(
        "Summaries evaluated:",
        len(evaluation_rows),
    )
    print(
        f"Average precision: "
        f"{average_precision:.4f}"
    )
    print(
        f"Average recall:    "
        f"{average_recall:.4f}"
    )
    print(
        f"Average F1:        "
        f"{average_f1:.4f}"
    )
    print(
        "Target:",
        "> 0.4000",
    )
    print(
        "Meets target:",
        average_f1 > 0.4,
    )

    print("\nHuman ratings completed:")

    for column, result in completed_ratings.items():
        print(
            f"{column}: "
            f"{result['completed']}/20"
        )

    print("\nReport saved to:")
    print(report_file)

    print("\nDetailed scores saved to:")
    print(detailed_file)


if __name__ == "__main__":
    main()

