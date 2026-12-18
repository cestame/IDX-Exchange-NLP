"""Regression tests for the final project fixes."""

import pytest

from demo.app import listing_lookup, load_signals
from scripts.compliance_checker import ComplianceChecker
from scripts.query_parser import QueryParser


@pytest.mark.parametrize(
    "query, condition",
    [
        ("2 bathroom home", "LM_Dec_3 = %s"),
        ("at least 2 bathrooms", "LM_Dec_3 >= %s"),
        ("up to 3 bathrooms", "LM_Dec_3 <= %s"),
    ],
)
def test_bathroom_sql_uses_schema_column(query, condition):
    parser = QueryParser()
    sql, _ = parser.to_sql(parser.parse(query))

    assert condition in sql
    assert "L_Keyword3" not in sql


@pytest.mark.parametrize(
    "text",
    [
        "Condo in a 55 plus active adult community.",
        "Home in a 55+ adult community.",
        "Located in an active adult community.",
    ],
)
def test_older_persons_housing_goes_to_review(text):
    result = ComplianceChecker().check_listing(text)

    assert result["can_publish"] is True
    assert result["requires_review"] is True


@pytest.mark.parametrize(
    "text",
    [
        "Quiet adult community.",
        "Adults only. This is an active adult community.",
    ],
)
def test_adult_preference_is_still_blocked(text):
    result = ComplianceChecker().check_listing(text)

    assert result["can_publish"] is False


def test_signals_are_available_for_every_listing():
    signals = load_signals()

    assert set(listing_lookup) <= set(signals)
