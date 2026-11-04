"""Measure semantic-search latency on 10,000 listings."""

import statistics
import time
from pathlib import Path

import pandas as pd

from scripts.semantic_search import SemanticSearcher


def main():
    project_root = Path(__file__).resolve().parents[1]

    listings_file = (
        project_root
        / "data"
        / "processed"
        / "listing_sample_cleaned.csv"
    )

    df = pd.read_csv(listings_file)

    original_remarks = (
        df["cleaned_remarks"]
        .fillna("")
        .astype(str)
        .tolist()
    )

    # Repeat the available listings until there are
    # exactly 10,000 remarks for the benchmark.
    repeats = (
        10_000 // len(original_remarks)
    ) + 1

    benchmark_remarks = (
        original_remarks * repeats
    )[:10_000]

    print(
        "Benchmark listings:",
        len(benchmark_remarks),
    )

    searcher = SemanticSearcher()

    # Index creation is not part of search latency.
    searcher.build_index(benchmark_remarks)

    queries = [
        "quiet home surrounded by nature",
        "home with space for entertaining",
        "condo near restaurants and transportation",
        "house suitable for multiple generations",
        "home with a private swimming pool",
    ]

    # Warm up the model before measuring.
    searcher.search(
        "warm-up search",
        top_k=10,
    )

    latencies = []

    # Run every query multiple times.
    for _ in range(5):
        for query in queries:
            start = time.perf_counter()

            searcher.search(
                query,
                top_k=10,
            )

            elapsed_ms = (
                time.perf_counter() - start
            ) * 1000

            latencies.append(elapsed_ms)

    average_latency = statistics.mean(
        latencies
    )

    median_latency = statistics.median(
        latencies
    )

    maximum_latency = max(latencies)

    sorted_latencies = sorted(latencies)

    percentile_95_position = int(
        0.95 * len(sorted_latencies)
    ) - 1

    percentile_95 = sorted_latencies[
        percentile_95_position
    ]

    print("\nSEARCH LATENCY RESULTS")
    print("Searches measured:", len(latencies))
    print(
        f"Average: {average_latency:.2f} ms"
    )
    print(
        f"Median: {median_latency:.2f} ms"
    )
    print(
        f"95th percentile: {percentile_95:.2f} ms"
    )
    print(
        f"Maximum: {maximum_latency:.2f} ms"
    )

    if average_latency < 100:
        print("PASS: Average latency is under 100 ms.")
    else:
        print("FAIL: Average latency is not under 100 ms.")


if __name__ == "__main__":
    main()
