"""Week 9 Fair Housing compliance checking."""

import re


class ComplianceChecker:
    """Screen listing text for possible Fair Housing concerns."""

    def __init__(self):
        self.pattern_library = [
            # -------------------------------------------------
            # Familial status: errors
            # -------------------------------------------------
            {
                "category": "familial_status",
                "name": "no children",
                "regex": r"\bno\s+(?:children|kids|teenagers|teens)\b",
                "severity": "error",
                "message": (
                    "The listing excludes families with children."
                ),
                "suggestion": (
                    "Remove the restriction and describe the "
                    "property rather than preferred occupants."
                ),
            },
            {
                "category": "familial_status",
                "name": "adults only",
                "regex": r"\badults?\s+only\b",
                "severity": "error",
                "message": (
                    "The listing expresses an adults-only "
                    "occupancy preference."
                ),
                "suggestion": (
                    "Remove the occupancy preference. If this is "
                    "legally qualified housing for older persons, "
                    "verify and document the exemption."
                ),
            },
            {
                "category": "familial_status",
                "name": "adult community",
                "regex": (
                    r"(?<!active )(?<!55\+ )(?<!62\+ )(?<!plus )"
                    r"\badult(?:s)?\s+"
                    r"(?:building|community|complex)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing may express an adult occupancy "
                    "preference."
                ),
                "suggestion": (
                    "Use property-focused language unless a "
                    "verified housing-for-older-persons exemption "
                    "applies."
                ),
            },
            {
                "category": "familial_status",
                "name": "preferred household type",
                "regex": (
                    r"\b(?:perfect|ideal)\s+for\s+"
                    r"(?:singles?|couples?|adults?)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing identifies a preferred household "
                    "type."
                ),
                "suggestion": (
                    "Describe the property instead of the preferred "
                    "occupants."
                ),
            },
            {
                "category": "familial_status",
                "name": "occupancy preference",
                "regex": (
                    r"\b(?:singles?|couples?)\s+only\b"
                ),
                "severity": "error",
                "message": (
                    "The listing limits housing to a preferred "
                    "household type."
                ),
                "suggestion": (
                    "Remove language limiting occupancy by "
                    "household or familial status."
                ),
            },
            {
                "category": "familial_status",
                "name": "no families",
                "regex": r"\bno\s+famil(?:y|ies)\b",
                "severity": "error",
                "message": (
                    "The listing excludes families."
                ),
                "suggestion": (
                    "Remove the restriction and describe property "
                    "features instead."
                ),
            },
            {
                "category": "familial_status",
                "name": "without children",
                "regex": (
                    r"\b(?:singles?|couples?|adults?)\s+"
                    r"without\s+children\b"
                ),
                "severity": "error",
                "message": (
                    "The listing expresses a preference based on "
                    "familial status."
                ),
                "suggestion": (
                    "Remove references to whether occupants have "
                    "children."
                ),
            },

            # -------------------------------------------------
            # Disability: errors
            # -------------------------------------------------
            {
                "category": "disability",
                "name": "no wheelchairs",
                "regex": r"\bno\s+wheelchairs?\b",
                "severity": "error",
                "message": (
                    "The listing excludes wheelchair users."
                ),
                "suggestion": (
                    "Remove disability-based restrictions. "
                    "Objective accessibility features may be "
                    "described."
                ),
            },
            {
                "category": "disability",
                "name": "able-bodied requirement",
                "regex": (
                    r"\b(?:must\s+be\s+able[-\s]?bodied|"
                    r"able[-\s]?bodied(?:\s+\w+){0,2}\s+only)\b"
                ),
                "severity": "error",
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
                "name": "no disabled people",
                "regex": (
                    r"\bno\s+(?:disabled|handicapped)\s+"
                    r"(?:people|persons?|residents?|tenants?)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing excludes people with disabilities."
                ),
                "suggestion": (
                    "Remove disability-based exclusions."
                ),
            },
            {
                "category": "disability",
                "name": "not suitable for disabled people",
                "regex": (
                    r"\bnot\s+suitable\s+for\s+"
                    r"(?:disabled|handicapped)\s+"
                    r"(?:people|persons?|residents?|tenants?)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing discourages people with "
                    "disabilities."
                ),
                "suggestion": (
                    "Describe objective property features and "
                    "accessibility instead."
                ),
            },

            # -------------------------------------------------
            # Race or color: errors and warnings
            # -------------------------------------------------
            {
                "category": "race_or_color",
                "name": "racial neighborhood description",
                "regex": (
                    r"\b(?:white|black|asian|hispanic|latino)\s+"
                    r"(?:area|community|neighborhood|district)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing describes the neighborhood using "
                    "race or color."
                ),
                "suggestion": (
                    "Use objective property and location "
                    "information instead."
                ),
            },
            {
                "category": "race_or_color",
                "name": "racial occupancy preference",
                "regex": (
                    r"\b(?:white|black|asian|hispanic|latino)\s+"
                    r"(?:applicants?|buyers?|occupants?|"
                    r"residents?|tenants?)\s+"
                    r"(?:only|preferred)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing expresses a racial occupancy "
                    "preference."
                ),
                "suggestion": (
                    "Remove all race- or color-based preferences."
                ),
            },
            {
                "category": "race_or_color",
                "name": "race preferred",
                "regex": (
                    r"\b(?:white|black|asian|hispanic|latino)\s+"
                    r"(?:only|preferred)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing expresses a racial preference."
                ),
                "suggestion": (
                    "Remove all race- or color-based preferences."
                ),
            },
            {
                "category": "race_or_color",
                "name": "ethnic description",
                "regex": (
                    r"\bethnic\s+"
                    r"(?:area|community|neighborhood|district)\b"
                ),
                "severity": "warning",
                "message": (
                    "This may describe the demographics of the "
                    "area."
                ),
                "suggestion": (
                    "Use objective property and location "
                    "information instead."
                ),
            },
            {
                "category": "race_or_color",
                "name": "diverse area",
                "regex": (
                    r"\bdiverse\s+"
                    r"(?:area|community|neighborhood)\b"
                ),
                "severity": "warning",
                "message": (
                    "This may be a demographic description of the "
                    "neighborhood."
                ),
                "suggestion": (
                    "Use objective location and property "
                    "information instead."
                ),
            },

            # -------------------------------------------------
            # Religion: errors
            # -------------------------------------------------
            {
                "category": "religion",
                "name": "religious community",
                "regex": (
                    r"\b(?:christian|jewish|muslim|catholic|"
                    r"protestant|hindu|buddhist)\s+"
                    r"(?:area|building|community|home|"
                    r"neighborhood)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing describes housing by religion."
                ),
                "suggestion": (
                    "Remove religious descriptions of residents "
                    "or neighborhoods."
                ),
            },
            {
                "category": "religion",
                "name": "religious occupancy preference",
                "regex": (
                    r"\b(?:christian|jewish|muslim|catholic|"
                    r"protestant|hindu|buddhist)s?\s+"
                    r"(?:(?:applicants?|buyers?|occupants?|"
                    r"residents?|tenants?)\s+)?"
                    r"(?:only|preferred)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing expresses a religious occupancy "
                    "preference."
                ),
                "suggestion": (
                    "Remove preferences based on religion."
                ),
            },

            # -------------------------------------------------
            # Sex: errors
            # -------------------------------------------------
            {
                "category": "sex",
                "name": "sex-based occupancy preference",
                "regex": (
                    r"\b(?:men|women|male|female)\s+"
                    r"(?:(?:applicants?|buyers?|occupants?|"
                    r"residents?|tenants?)\s+)?"
                    r"(?:only|preferred)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing expresses an occupancy preference "
                    "based on sex."
                ),
                "suggestion": (
                    "Remove sex-based occupancy preferences."
                ),
            },

            # -------------------------------------------------
            # National origin: errors
            # -------------------------------------------------
            {
                "category": "national_origin",
                "name": "Americans only",
                "regex": r"\bamericans?\s+only\b",
                "severity": "error",
                "message": (
                    "The listing expresses a national-origin "
                    "preference."
                ),
                "suggestion": (
                    "Remove national-origin restrictions."
                ),
            },
            {
                "category": "national_origin",
                "name": "no immigrants or foreigners",
                "regex": (
                    r"\bno\s+(?:immigrants?|foreigners?)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing excludes people based on national "
                    "origin or immigration-related language."
                ),
                "suggestion": (
                    "Remove national-origin exclusions."
                ),
            },
            {
                "category": "national_origin",
                "name": "English language requirement",
                "regex": (
                    r"\b(?:must\s+(?:speak|read|write)\s+english|"
                    r"english\s+speakers?\s+only)\b"
                ),
                "severity": "error",
                "message": (
                    "The listing contains an English-language "
                    "occupancy requirement."
                ),
                "suggestion": (
                    "Remove language requirements that may indicate "
                    "a national-origin preference."
                ),
            },

            # -------------------------------------------------
            # Context-sensitive warnings
            # -------------------------------------------------
            {
                "category": "possible_steering",
                "name": "safe neighborhood",
                "regex": (
                    r"\b(?:safe|crime[-\s]?free)\s+"
                    r"(?:area|community|neighborhood)\b"
                ),
                "severity": "warning",
                "message": (
                    "This is a subjective neighborhood-safety "
                    "claim that should be reviewed."
                ),
                "suggestion": (
                    "Use objective location facts and allow buyers "
                    "to research neighborhood information."
                ),
            },
            {
                "category": "familial_status",
                "name": "family-friendly",
                "regex": r"\bfamily[-\s]?friendly\b",
                "severity": "warning",
                "message": (
                    "This phrase may imply a preferred household "
                    "type."
                ),
                "suggestion": (
                    "Describe specific features such as parks, "
                    "bedroom count, or outdoor space."
                ),
            },

            # -------------------------------------------------
            # Informational review: older-persons housing
            # -------------------------------------------------
            {
                "category": "older_persons_housing",
                "name": "age-restricted community",
                "regex": (
                    r"\b(?:(?:(?:55|62)(?:\s*\+|\s+plus)\s+)"
                    r"(?:active\s+)?(?:adult\s+|senior\s+)?"
                    r"|active\s+adult\s+|senior\s+)"
                    r"(?:community|housing|living|residence)\b"
                ),
                "severity": "info",
                "message": (
                    "The listing appears to advertise "
                    "age-restricted housing."
                ),
                "suggestion": (
                    "Verify that the property qualifies for the "
                    "applicable housing-for-older-persons "
                    "exemption before publication."
                ),
            },
        ]

        self.compiled_patterns = []

        for rule in self.pattern_library:
            compiled_rule = dict(rule)
            compiled_rule["compiled_regex"] = re.compile(
                rule["regex"],
                flags=re.IGNORECASE,
            )

            self.compiled_patterns.append(
                compiled_rule
            )

    def check_listing(self, text):
        """Check one listing description for compliance concerns."""
        if not isinstance(text, str):
            text = ""

        violations = []

        for rule in self.compiled_patterns:
            for match in rule["compiled_regex"].finditer(text):
                violations.append(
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

        violations.sort(
            key=lambda item: (
                item["start"],
                severity_order[item["severity"]],
            )
        )

        error_count = sum(
            item["severity"] == "error"
            for item in violations
        )

        warning_count = sum(
            item["severity"] == "warning"
            for item in violations
        )

        info_count = sum(
            item["severity"] == "info"
            for item in violations
        )

        return {
            # Fully compliant means no error or warning.
            "compliant": (
                error_count == 0
                and warning_count == 0
            ),

            # Errors block automatic publication.
            "can_publish": error_count == 0,

            # Warnings and informational findings require review.
            "requires_review": (
                warning_count > 0
                or info_count > 0
            ),

            "violations": violations,

            "summary": {
                "errors": error_count,
                "warnings": warning_count,
                "info": info_count,
                "total": len(violations),
            },
        }

    def check_many(self, texts):
        """Check multiple listing descriptions."""
        return [
            self.check_listing(text)
            for text in texts
        ]