"""Week 9 Fair Housing compliance screening.

This module flags potentially discriminatory language in real-estate
listings. It is a screening tool and does not make a final legal
determination.
"""

import re


class ComplianceChecker:
    """Detect potentially discriminatory listing language."""

    def __init__(self):
        self.pattern_library = [
            # -------------------------------------------------
            # Familial status
            # -------------------------------------------------
            {
                "category": "familial_status",
                "severity": "error",
                "name": "no children",
                "regex": (
                    r"\bno\s+"
                    r"(?:children|kids|teenagers|teens|minors)"
                    r"\b"
                ),
                "message": (
                    "The listing excludes families with "
                    "children."
                ),
                "suggestion": (
                    "Remove the restriction and describe "
                    "the property rather than preferred occupants."
                ),
            },
            {
                "category": "familial_status",
                "severity": "error",
                "name": "adults only",
                "regex": r"\badults?\s+only\b",
                "message": (
                    "The listing expresses an adults-only "
                    "occupancy preference."
                ),
                "suggestion": (
                    "Remove the occupancy preference. If this "
                    "is legally qualified housing for older "
                    "persons, verify and document the exemption."
                ),
            },
            {
                "category": "familial_status",
                "severity": "error",
                "name": "adult building",
                "regex": r"\badult\s+(?:building|community)\b",
                "message": (
                    "The listing may indicate an unlawful "
                    "familial-status preference."
                ),
                "suggestion": (
                    "Remove the phrase unless a valid housing-"
                    "for-older-persons exemption is documented."
                ),
            },
            {
                "category": "familial_status",
                "severity": "error",
                "name": "perfect for singles",
                "regex": (
                    r"\b(?:perfect|ideal|best|suitable)\s+for\s+"
                    r"(?:singles?|couples?|adults?)\b"
                ),
                "message": (
                    "The listing expresses a preference for "
                    "a particular household type."
                ),
                "suggestion": (
                    "Describe the home's size, layout, and "
                    "features instead of preferred occupants."
                ),
            },
            {
                "category": "familial_status",
                "severity": "error",
                "name": "singles only",
                "regex": (
                    r"\b(?:singles?|couples?)\s+only\b"
                ),
                "message": (
                    "The listing limits occupancy to a "
                    "particular household type."
                ),
                "suggestion": (
                    "Remove the household-type restriction."
                ),
            },
            {
                "category": "familial_status",
                "severity": "error",
                "name": "no families",
                "regex": (
                    r"\b(?:no|not\s+for)\s+famil(?:y|ies)\b"
                ),
                "message": (
                    "The listing excludes families."
                ),
                "suggestion": (
                    "Remove the exclusion and describe only "
                    "property characteristics."
                ),
            },

            # -------------------------------------------------
            # Disability
            # -------------------------------------------------
            {
                "category": "disability",
                "severity": "error",
                "name": "no wheelchairs",
                "regex": (
                    r"\bno\s+wheelchairs?"
                    r"(?:\s+allowed)?\b"
                ),
                "message": (
                    "The listing excludes wheelchair users."
                ),
                "suggestion": (
                    "Remove the exclusion. Describe physical "
                    "features objectively instead."
                ),
            },
            {
                "category": "disability",
                "severity": "error",
                "name": "must be able-bodied",
                "regex": (
                    r"\bmust\s+be\s+able[-\s]?bodied\b"
                ),
                "message": (
                    "The listing requires occupants to be "
                    "able-bodied."
                ),
                "suggestion": (
                    "Remove requirements based on disability."
                ),
            },
            {
                "category": "disability",
                "severity": "error",
                "name": "able-bodied only",
                "regex": (
                    r"\bable[-\s]?bodied\s+only\b"
                ),
                "message": (
                    "The listing expresses a disability-based "
                    "occupancy preference."
                ),
                "suggestion": (
                    "Remove the occupant-based restriction."
                ),
            },
            {
                "category": "disability",
                "severity": "error",
                "name": "no disabled persons",
                "regex": (
                    r"\bno\s+"
                    r"(?:disabled|handicapped)\s+"
                    r"(?:people|persons?|tenants?|residents?)\b"
                ),
                "message": (
                    "The listing explicitly excludes people "
                    "with disabilities."
                ),
                "suggestion": (
                    "Remove the exclusion."
                ),
            },
            {
                "category": "disability",
                "severity": "error",
                "name": "not suitable for disabled persons",
                "regex": (
                    r"\bnot\s+suitable\s+for\s+"
                    r"(?:disabled|handicapped)\s+"
                    r"(?:people|persons?|tenants?|residents?)\b"
                ),
                "message": (
                    "The listing discourages people with "
                    "disabilities."
                ),
                "suggestion": (
                    "Describe property features objectively "
                    "without judging who should live there."
                ),
            },

            # -------------------------------------------------
            # Race and color
            # -------------------------------------------------
            {
                "category": "race_or_color",
                "severity": "error",
                "name": "racial neighborhood description",
                "regex": (
                    r"\b(?:white|black|caucasian|asian|"
                    r"hispanic|latino)\s+"
                    r"(?:area|neighborhood|community|building)"
                    r"\b"
                ),
                "message": (
                    "The listing describes an area or housing "
                    "community by race or ethnicity."
                ),
                "suggestion": (
                    "Remove racial or ethnic descriptions."
                ),
            },
            {
                "category": "race_or_color",
                "severity": "error",
                "name": "race only",
                "regex": (
                    r"\b(?:white|black|caucasian|asian|"
                    r"hispanic|latino)\s+only\b"
                ),
                "message": (
                    "The listing expresses an explicit "
                    "race-based restriction."
                ),
                "suggestion": (
                    "Remove the restriction immediately."
                ),
            },
            {
                "category": "race_or_color",
                "severity": "warning",
                "name": "ethnic",
                "regex": r"\bethnic\b",
                "message": (
                    "The word 'ethnic' may be describing "
                    "residents or neighborhood demographics."
                ),
                "suggestion": (
                    "Review the context. Describe objective "
                    "location features instead of demographics."
                ),
            },
            {
                "category": "race_or_color",
                "severity": "warning",
                "name": "diverse area",
                "regex": (
                    r"\bdiverse\s+"
                    r"(?:area|neighborhood|community)\b"
                ),
                "message": (
                    "This may be a demographic description "
                    "of the neighborhood."
                ),
                "suggestion": (
                    "Use objective location and property "
                    "information instead."
                ),
            },

            # -------------------------------------------------
            # Religion
            # -------------------------------------------------
            {
                "category": "religion",
                "severity": "error",
                "name": "religious community",
                "regex": (
                    r"\b(?:christian|jewish|muslim|"
                    r"catholic|hindu|buddhist)\s+"
                    r"(?:community|neighborhood|building|home)"
                    r"\b"
                ),
                "message": (
                    "The listing describes housing by the "
                    "religion of preferred residents."
                ),
                "suggestion": (
                    "Remove religious descriptions of "
                    "residents or neighborhoods."
                ),
            },
            {
                "category": "religion",
                "severity": "error",
                "name": "religion only",
                "regex": (
                    r"\b(?:christians?|jews?|muslims?|"
                    r"catholics?|hindus?|buddhists?)\s+only\b"
                ),
                "message": (
                    "The listing expresses an explicit "
                    "religion-based restriction."
                ),
                "suggestion": (
                    "Remove the restriction immediately."
                ),
            },
            {
                "category": "religion",
                "severity": "error",
                "name": "religion preferred",
                "regex": (
                    r"\b(?:christian|jewish|muslim|"
                    r"catholic|hindu|buddhist)\s+"
                    r"(?:preferred|preference)\b"
                ),
                "message": (
                    "The listing expresses a religious "
                    "preference."
                ),
                "suggestion": (
                    "Remove the religious preference."
                ),
            },

            # -------------------------------------------------
            # Sex
            # -------------------------------------------------
            {
                "category": "sex",
                "severity": "error",
                "name": "sex only",
                "regex": (
                    r"\b(?:men|women|males?|females?)\s+only\b"
                ),
                "message": (
                    "The listing expresses a sex-based "
                    "occupancy restriction."
                ),
                "suggestion": (
                    "Remove the restriction."
                ),
            },
            {
                "category": "sex",
                "severity": "error",
                "name": "sex preferred",
                "regex": (
                    r"\b(?:male|female|men|women)\s+"
                    r"(?:preferred|preference)\b"
                ),
                "message": (
                    "The listing expresses a preference "
                    "based on sex."
                ),
                "suggestion": (
                    "Remove the preference."
                ),
            },

            # -------------------------------------------------
            # National origin
            # -------------------------------------------------
            {
                "category": "national_origin",
                "severity": "error",
                "name": "Americans only",
                "regex": r"\bamericans?\s+only\b",
                "message": (
                    "The listing expresses a national-origin "
                    "restriction."
                ),
                "suggestion": (
                    "Remove the restriction."
                ),
            },
            {
                "category": "national_origin",
                "severity": "error",
                "name": "no immigrants",
                "regex": (
                    r"\bno\s+(?:immigrants?|foreigners?)\b"
                ),
                "message": (
                    "The listing excludes people based on "
                    "national origin or immigration status."
                ),
                "suggestion": (
                    "Remove the exclusion."
                ),
            },
            {
                "category": "national_origin",
                "severity": "error",
                "name": "must speak English",
                "regex": (
                    r"\b(?:must|required\s+to)\s+"
                    r"(?:speak|read|write)\s+english\b"
                ),
                "message": (
                    "The listing contains a blanket "
                    "English-language requirement."
                ),
                "suggestion": (
                    "Remove the language-based restriction "
                    "and obtain legal review if a requirement "
                    "is believed to be necessary."
                ),
            },
            {
                "category": "national_origin",
                "severity": "error",
                "name": "English speakers only",
                "regex": (
                    r"\benglish[-\s]?speakers?\s+only\b"
                ),
                "message": (
                    "The listing limits housing to English "
                    "speakers."
                ),
                "suggestion": (
                    "Remove the restriction."
                ),
            },

            # -------------------------------------------------
            # Context-sensitive warnings
            # -------------------------------------------------
            {
                "category": "steering_language",
                "severity": "warning",
                "name": "safe neighborhood",
                "regex": (
                    r"\b(?:safe|crime[-\s]?free)\s+"
                    r"(?:area|neighborhood|community)\b"
                ),
                "message": (
                    "This is a subjective neighborhood claim "
                    "that should be reviewed."
                ),
                "suggestion": (
                    "Use objective location information and "
                    "direct users to independent public data."
                ),
            },
            {
                "category": "familial_status",
                "severity": "warning",
                "name": "family friendly",
                "regex": (
                    r"\bfamily[-\s]?friendly\b"
                ),
                "message": (
                    "This wording may imply a preference for "
                    "a particular household type."
                ),
                "suggestion": (
                    "Describe the property's rooms, outdoor "
                    "space, or nearby amenities instead."
                ),
            },

            # -------------------------------------------------
            # Informational review items
            # -------------------------------------------------
            {
                "category": "older_persons_housing",
                "severity": "info",
                "name": "age-restricted community",
                "regex": (
                    r"\b(?:55\+|62\+|senior)\s+"
                    r"(?:community|housing|residence|living)\b"
                ),
                "message": (
                    "The listing appears to advertise "
                    "age-restricted housing."
                ),
                "suggestion": (
                    "Verify that the property qualifies for "
                    "the applicable housing-for-older-persons "
                    "exemption before publication."
                ),
            },
        ]

        self.compiled_patterns = []

        for rule in self.pattern_library:
            compiled_rule = rule.copy()

            compiled_rule["compiled_regex"] = re.compile(
                rule["regex"],
                flags=re.IGNORECASE,
            )

            self.compiled_patterns.append(
                compiled_rule
            )

    def check_listing(self, text):
        """Check one listing description for compliance findings."""
        if text is None:
            text = ""

        if not isinstance(text, str):
            text = str(text)

        findings = []
        seen = set()

        for rule in self.compiled_patterns:
            for match in rule["compiled_regex"].finditer(text):
                finding_key = (
                    rule["category"],
                    rule["severity"],
                    match.start(),
                    match.end(),
                )

                if finding_key in seen:
                    continue

                seen.add(finding_key)

                findings.append(
                    {
                        "category": rule["category"],
                        "pattern": rule["name"],
                        "matched_text": match.group(0),
                        "severity": rule["severity"],
                        "message": rule["message"],
                        "suggestion": rule["suggestion"],
                        "start": match.start(),
                        "end": match.end(),
                    }
                )

        severity_order = {
            "error": 0,
            "warning": 1,
            "info": 2,
        }

        findings.sort(
            key=lambda finding: (
                severity_order[
                    finding["severity"]
                ],
                finding["start"],
            )
        )

        error_count = sum(
            finding["severity"] == "error"
            for finding in findings
        )

        warning_count = sum(
            finding["severity"] == "warning"
            for finding in findings
        )

        info_count = sum(
            finding["severity"] == "info"
            for finding in findings
        )

        return {
            "compliant": (
                error_count == 0
                and warning_count == 0
            ),
            "can_publish": error_count == 0,
            "requires_review": (
                warning_count > 0
                or info_count > 0
            ),
            "violations": findings,
            "summary": {
                "errors": error_count,
                "warnings": warning_count,
                "info": info_count,
                "total": len(findings),
            },
        }

    def check_many(self, texts):
        """Check several listing descriptions."""
        return [
            self.check_listing(text)
            for text in texts
        ]
