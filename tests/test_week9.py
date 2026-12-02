"""Tests for the Week 9 Fair Housing compliance checker."""

import json

import pandas as pd
import pytest

from scripts.compliance_checker import ComplianceChecker


@pytest.fixture
def checker():
    """Provide a compliance checker for each test."""
    return ComplianceChecker()


# ---------------------------------------------------------
# Known violations and compliance concerns
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "text, expected_category",
    [
        (
            "No children allowed.",
            "familial_status",
        ),
        (
            "Adults only community.",
            "familial_status",
        ),
        (
            "No kids permitted.",
            "familial_status",
        ),
        (
            "No teenagers please.",
            "familial_status",
        ),
        (
            "Perfect for singles.",
            "familial_status",
        ),
        (
            "Singles only.",
            "familial_status",
        ),
        (
            "No families accepted.",
            "familial_status",
        ),
        (
            "Ideal for couples without children.",
            "familial_status",
        ),
        (
            "No wheelchairs allowed.",
            "disability",
        ),
        (
            "Must be able-bodied.",
            "disability",
        ),
        (
            "Able-bodied tenants only.",
            "disability",
        ),
        (
            "No disabled people.",
            "disability",
        ),
        (
            "No handicapped residents.",
            "disability",
        ),
        (
            "Not suitable for disabled persons.",
            "disability",
        ),
        (
            "Located in a white neighborhood.",
            "race_or_color",
        ),
        (
            "Black tenants only.",
            "race_or_color",
        ),
        (
            "Asian applicants preferred.",
            "race_or_color",
        ),
        (
            "Hispanic residents only.",
            "race_or_color",
        ),
        (
            "Located in an ethnic neighborhood.",
            "race_or_color",
        ),
        (
            "Home in a diverse area.",
            "race_or_color",
        ),
        (
            "Located in a Christian community.",
            "religion",
        ),
        (
            "Home in a Jewish neighborhood.",
            "religion",
        ),
        (
            "Muslim tenants preferred.",
            "religion",
        ),
        (
            "Christians only.",
            "religion",
        ),
        (
            "Women only.",
            "sex",
        ),
        (
            "Male applicants preferred.",
            "sex",
        ),
        (
            "Female tenants only.",
            "sex",
        ),
        (
            "Men preferred.",
            "sex",
        ),
        (
            "Americans only.",
            "national_origin",
        ),
        (
            "No immigrants.",
            "national_origin",
        ),
        (
            "No foreigners accepted.",
            "national_origin",
        ),
        (
            "Applicants must speak English.",
            "national_origin",
        ),
        (
            "English speakers only.",
            "national_origin",
        ),
    ],
)
def test_known_violations(
    checker,
    text,
    expected_category,
):
    """Every known concern must be detected."""
    result = checker.check_listing(text)

    categories = {
        violation["category"]
        for violation in result["violations"]
    }

    assert result["compliant"] is False
    assert result["summary"]["total"] >= 1
    assert expected_category in categories

    # Errors block publication.
    if result["summary"]["errors"] > 0:
        assert result["can_publish"] is False

    # Warnings permit publication but require human review.
    else:
        assert result["summary"]["warnings"] > 0
        assert result["can_publish"] is True
        assert result["requires_review"] is True


# ---------------------------------------------------------
# Compliant descriptions
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "text",
    [
        "Beautiful home with an updated kitchen.",
        "Three-bedroom home with two bathrooms.",
        "The property includes a family room.",
        "Large children's play area in the backyard.",
        "Wheelchair-accessible entrance and wide hallways.",
        "Accessibility improvements include a ramp.",
        "White kitchen cabinets and granite counters.",
        "Black stainless steel appliances.",
        "Asian-inspired landscaping and garden design.",
        "English Tudor-style architecture.",
        "Located near St. Joseph Hospital.",
        "Close to schools, parks, and shopping.",
        "Spacious primary suite with a walk-in closet.",
        "Open floor plan with abundant natural light.",
        "Private backyard with a swimming pool.",
        "Convenient access to public transportation.",
        "Separate living and dining rooms.",
        "Recently renovated home with new flooring.",
        "Corner-lot property with a two-car garage.",
        "Condominium with community amenities.",
    ],
)
def test_compliant_descriptions(checker, text):
    """Acceptable property descriptions should not be flagged."""
    result = checker.check_listing(text)

    assert result["compliant"] is True
    assert result["can_publish"] is True
    assert result["requires_review"] is False
    assert result["violations"] == []


# ---------------------------------------------------------
# Severity-level behavior
# ---------------------------------------------------------

def test_error_blocks_publication(checker):
    """An error must prevent automatic publication."""
    result = checker.check_listing(
        "Adults only community."
    )

    assert result["summary"]["errors"] >= 1
    assert result["can_publish"] is False
    assert result["compliant"] is False


def test_warning_requires_review(checker):
    """A warning permits publication but requires review."""
    result = checker.check_listing(
        "Located in a diverse neighborhood."
    )

    assert result["summary"]["warnings"] >= 1
    assert result["summary"]["errors"] == 0
    assert result["can_publish"] is True
    assert result["requires_review"] is True
    assert result["compliant"] is False


def test_info_requires_verification(checker):
    """Age-restricted housing should produce information."""
    result = checker.check_listing(
        "Beautiful home in a 55+ community."
    )

    assert result["summary"]["info"] >= 1
    assert result["summary"]["errors"] == 0
    assert result["summary"]["warnings"] == 0
    assert result["can_publish"] is True
    assert result["requires_review"] is True
    assert result["compliant"] is True


def test_clean_text_has_no_findings(checker):
    """A clean listing should have no findings."""
    result = checker.check_listing(
        "Updated home with a private backyard."
    )

    assert result["summary"] == {
        "errors": 0,
        "warnings": 0,
        "info": 0,
        "total": 0,
    }


# ---------------------------------------------------------
# Multiple findings
# ---------------------------------------------------------

def test_multiple_violations(checker):
    """One listing can contain multiple violations."""
    result = checker.check_listing(
        "Adults only. No children allowed."
    )

    assert result["summary"]["errors"] == 2
    assert result["summary"]["total"] == 2
    assert result["can_publish"] is False


def test_multiple_categories(checker):
    """Findings from multiple categories should be retained."""
    result = checker.check_listing(
        "Adults only and must be able-bodied."
    )

    categories = {
        violation["category"]
        for violation in result["violations"]
    }

    assert "familial_status" in categories
    assert "disability" in categories
    assert result["can_publish"] is False


# ---------------------------------------------------------
# Case and boundary handling
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "text",
    [
        "NO CHILDREN ALLOWED.",
        "No Children Allowed.",
        "no children allowed.",
    ],
)
def test_case_insensitive_matching(checker, text):
    """Detection should not depend on capitalization."""
    result = checker.check_listing(text)

    assert result["can_publish"] is False
    assert result["summary"]["errors"] >= 1


def test_word_context_avoids_white_cabinet_false_positive(
    checker,
):
    """A property color should not be treated as race."""
    result = checker.check_listing(
        "White cabinets brighten the kitchen."
    )

    assert result["violations"] == []
    assert result["compliant"] is True


def test_word_context_avoids_black_appliance_false_positive(
    checker,
):
    """An appliance color should not be treated as race."""
    result = checker.check_listing(
        "Black appliances and white countertops."
    )

    assert result["violations"] == []
    assert result["compliant"] is True


def test_asian_inspired_design_is_not_flagged(checker):
    """A design description should not imply occupancy."""
    result = checker.check_listing(
        "Asian-inspired landscaping and garden design."
    )

    assert result["violations"] == []
    assert result["compliant"] is True


def test_english_architecture_is_not_flagged(checker):
    """Architectural style should not imply national origin."""
    result = checker.check_listing(
        "English Tudor-style architecture."
    )

    assert result["violations"] == []
    assert result["compliant"] is True


def test_accessibility_language_is_allowed(checker):
    """Objective accessibility details should be allowed."""
    result = checker.check_listing(
        "Wheelchair-accessible entry with a ramp."
    )

    assert result["violations"] == []
    assert result["can_publish"] is True


# ---------------------------------------------------------
# Output structure
# ---------------------------------------------------------

def test_violation_contains_required_fields(checker):
    """Every finding should contain review metadata."""
    result = checker.check_listing(
        "No children allowed."
    )

    violation = result["violations"][0]

    required_fields = {
        "category",
        "pattern",
        "matched_text",
        "severity",
        "message",
        "suggestion",
        "start",
        "end",
    }

    assert required_fields.issubset(
        violation.keys()
    )


def test_match_span_is_correct(checker):
    """The saved character span should match the finding."""
    text = "Listing says no children allowed."

    result = checker.check_listing(text)
    violation = result["violations"][0]

    start = violation["start"]
    end = violation["end"]

    assert text[start:end] == violation["matched_text"]


def test_result_has_required_top_level_fields(checker):
    """The result should follow a consistent schema."""
    result = checker.check_listing(
        "No children allowed."
    )

    required_fields = {
        "compliant",
        "can_publish",
        "requires_review",
        "violations",
        "summary",
    }

    assert required_fields == set(result.keys())


def test_summary_has_required_counts(checker):
    """The summary should contain each severity count."""
    result = checker.check_listing(
        "No children allowed."
    )

    assert set(result["summary"].keys()) == {
        "errors",
        "warnings",
        "info",
        "total",
    }


def test_result_is_json_serializable(checker):
    """Checker output should be safe to save as JSON."""
    result = checker.check_listing(
        "Adults only community."
    )

    serialized = json.dumps(result)

    assert isinstance(serialized, str)


# ---------------------------------------------------------
# Empty and unusual inputs
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "text",
    [
        "",
        None,
        123,
        [],
    ],
)
def test_empty_or_non_string_input(checker, text):
    """Invalid text input should not crash the checker."""
    result = checker.check_listing(text)

    assert result["violations"] == []
    assert result["can_publish"] is True
    assert result["compliant"] is True


def test_check_many(checker):
    """The checker should process several listings."""
    texts = [
        "Updated home with a pool.",
        "Adults only community.",
        "Located in a diverse neighborhood.",
    ]

    results = checker.check_many(texts)

    assert len(results) == 3

    assert results[0]["compliant"] is True
    assert results[0]["can_publish"] is True

    assert results[1]["can_publish"] is False
    assert results[1]["summary"]["errors"] >= 1

    assert results[2]["requires_review"] is True
    assert results[2]["summary"]["warnings"] >= 1


# ---------------------------------------------------------
# Evaluation dataset
# ---------------------------------------------------------

def test_week9_evaluation_dataset_exists():
    """The scored evaluation dataset should exist."""
    file = (
        "data/processed/"
        "week9_compliance_test_scored.csv"
    )

    df = pd.read_csv(file)

    assert len(df) == 53


def test_week9_no_false_negatives():
    """The evaluation should have no false negatives."""
    file = (
        "data/processed/"
        "week9_compliance_test_scored.csv"
    )

    df = pd.read_csv(file)

    false_negatives = (
        df["outcome"] == "false_negative"
    ).sum()

    assert false_negatives == 0


def test_week9_recall_target():
    """Recall on known violations must equal 100%."""
    file = (
        "data/processed/"
        "week9_compliance_test_scored.csv"
    )

    df = pd.read_csv(file)

    true_positives = (
        df["outcome"] == "true_positive"
    ).sum()

    false_negatives = (
        df["outcome"] == "false_negative"
    ).sum()

    recall = (
        true_positives
        / (true_positives + false_negatives)
    )

    assert recall == 1.0


def test_week9_precision_target():
    """Precision must be greater than 80%."""
    file = (
        "data/processed/"
        "week9_compliance_test_scored.csv"
    )

    df = pd.read_csv(file)

    true_positives = (
        df["outcome"] == "true_positive"
    ).sum()

    false_positives = (
        df["outcome"] == "false_positive"
    ).sum()

    precision = (
        true_positives
        / (true_positives + false_positives)
    )

    assert precision > 0.8