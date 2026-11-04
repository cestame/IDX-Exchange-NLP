"""Tests for Week 7 query-intent classification."""

import pandas as pd
import pytest

from scripts.query_intent_classifier import (
    QueryIntentClassifier,
)
from scripts.query_understanding import QueryUnderstanding


@pytest.fixture(scope="module")
def classifier():
    model = QueryIntentClassifier()

    model.load(
        "data/processed/query_intent_classifier.joblib"
    )

    return model


@pytest.fixture(scope="module")
def understanding():
    return QueryUnderstanding()


def test_dataset_has_200_queries():
    df = pd.read_csv(
        "data/processed/intent_queries.csv"
    )

    assert len(df) >= 200


def test_dataset_columns():
    df = pd.read_csv(
        "data/processed/intent_queries.csv"
    )

    assert {
        "query_id",
        "query",
        "intent",
    }.issubset(df.columns)


def test_dataset_has_no_missing_values():
    df = pd.read_csv(
        "data/processed/intent_queries.csv"
    )

    assert df.isna().sum().sum() == 0


def test_dataset_has_no_duplicate_queries():
    df = pd.read_csv(
        "data/processed/intent_queries.csv"
    )

    assert df["query"].duplicated().sum() == 0


def test_dataset_has_three_labels():
    df = pd.read_csv(
        "data/processed/intent_queries.csv"
    )

    assert set(df["intent"]) == {
        "browsing",
        "researching",
        "high_intent_inquiry",
    }


@pytest.mark.parametrize(
    "query,expected_intent",
    [
        (
            "show me homes with pools",
            "browsing",
        ),
        (
            "compare property taxes in Irvine and Anaheim",
            "researching",
        ),
        (
            "schedule a home tour for tomorrow",
            "high_intent_inquiry",
        ),
    ],
)
def test_expected_predictions(
    classifier,
    query,
    expected_intent,
):
    intent, confidence = classifier.predict(query)

    assert intent == expected_intent
    assert 0.0 <= confidence <= 1.0


def test_prediction_returns_tuple(classifier):
    result = classifier.predict(
        "show me homes in San Diego"
    )

    assert isinstance(result, tuple)
    assert len(result) == 2


def test_detailed_prediction_keys(classifier):
    result = classifier.predict_with_details(
        "show me homes with pools"
    )

    assert {
        "query",
        "intent",
        "confidence",
        "scores",
        "uncertain",
    }.issubset(result)


def test_all_class_scores_returned(classifier):
    result = classifier.predict_with_details(
        "show me homes with pools"
    )

    assert set(result["scores"]) == {
        "browsing",
        "researching",
        "high_intent_inquiry",
    }


def test_probabilities_sum_to_one(classifier):
    result = classifier.predict_with_details(
        "show me homes with pools"
    )

    total = sum(result["scores"].values())

    assert total == pytest.approx(1.0)


def test_uncertain_is_boolean(classifier):
    result = classifier.predict_with_details(
        "homes in San Diego"
    )

    assert isinstance(result["uncertain"], bool)


def test_low_confidence_is_uncertain(classifier):
    result = classifier.predict_with_details(
        "homes in San Diego"
    )

    if result["confidence"] < 0.60:
        assert result["uncertain"] is True
    else:
        assert result["uncertain"] is False


def test_query_understanding_keys(understanding):
    result = understanding.analyze(
        "3 bed in Irvine under 700k"
    )

    assert {
        "query",
        "filters",
        "intent",
        "confidence",
        "uncertain",
        "intent_scores",
    }.issubset(result)


def test_parser_integration(understanding):
    result = understanding.analyze(
        "3 bed in Irvine under 700k"
    )

    assert result["filters"]["bedrooms"] == 3
    assert result["filters"]["city"] == "Irvine"
    assert result["filters"]["price_max"] == 700000


def test_intent_integration(understanding):
    result = understanding.analyze(
        "schedule a home tour for tomorrow"
    )

    assert result["intent"] == "high_intent_inquiry"


def test_sql_integration(understanding):
    result = understanding.analyze_with_sql(
        "3 bed in Irvine under 700k"
    )

    assert "SELECT * FROM rets_property" in result["sql"]
    assert result["parameters"] == [
        700000,
        3,
        "Irvine",
    ]


def test_sql_is_parameterized(understanding):
    query = (
        "3 bed in Irvine under 700k "
        "with community pool"
    )

    result = understanding.analyze_with_sql(query)

    assert "%s" in result["sql"]
    assert "700000" not in result["sql"]
    assert 700000 in result["parameters"]


def test_model_save_and_load(classifier, tmp_path):
    model_file = tmp_path / "temporary_model.joblib"

    classifier.save(model_file)

    loaded_classifier = QueryIntentClassifier()
    loaded_classifier.load(model_file)

    original = classifier.predict(
        "show me homes with pools"
    )

    loaded = loaded_classifier.predict(
        "show me homes with pools"
    )

    assert loaded[0] == original[0]
    assert loaded[1] == pytest.approx(original[1])
