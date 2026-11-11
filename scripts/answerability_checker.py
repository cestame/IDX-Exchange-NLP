"""Week 8 query answerability checking."""

import re


class AnswerabilityChecker:
    """Explain whether a real-estate query can be answered."""

    def __init__(
        self,
        query_parser,
        schema_validator,
        taxonomy=None,
    ):
        self.parser = query_parser
        self.validator = schema_validator
        self.taxonomy = taxonomy or {}

        self.real_estate_keywords = {
            "house",
            "houses",
            "home",
            "homes",
            "property",
            "properties",
            "listing",
            "listings",
            "bed",
            "beds",
            "bedroom",
            "bedrooms",
            "bath",
            "baths",
            "bathroom",
            "bathrooms",
            "price",
            "priced",
            "sqft",
            "square feet",
            "pool",
            "garage",
            "condo",
            "condos",
            "townhouse",
            "townhouses",
            "apartment",
            "apartments",
            "real estate",
            "open house",
            "hoa",
        }

        self.taxonomy_terms = set()
        self._add_taxonomy_terms()

    def _add_taxonomy_terms(self):
        """Add Week 1 taxonomy terms to known vocabulary."""
        terms = self.taxonomy.get("terms", [])

        for item in terms:
            if not isinstance(item, dict):
                continue

            term = str(
                item.get("term", "")
            ).strip().lower()

            if term:
                self.taxonomy_terms.add(term)
                self.real_estate_keywords.add(term)

    def _is_real_estate_query(self, query):
        """Check whether a query uses real-estate language."""
        if not isinstance(query, str):
            return False

        query_lower = query.lower()

        return any(
            keyword in query_lower
            for keyword in self.real_estate_keywords
        )

    def _extract_location_candidate(self, query):
        """Extract possible city text following the word 'in'."""
        pattern = (
            r"\b(?:home|homes|house|houses|property|properties|"
            r"listing|listings|condo|condos|townhouse|townhouses)"
            r"\s+in\s+"
            r"([a-zA-Z][a-zA-Z .'-]*?)"
            r"(?=\s+(?:under|over|below|above|with|without|"
            r"between|at least|up to|for|that|and)\b|$)"
        )

        match = re.search(
            pattern,
            query,
            flags=re.IGNORECASE,
        )

        if not match:
            return None

        candidate = match.group(1).strip()

        candidate = re.sub(
            r"^(?:a|an|the)\s+",
            "",
            candidate,
            flags=re.IGNORECASE,
        )

        return candidate

    def _find_invalid_city(self, query, filters):
        """Find a city phrase that the parser did not recognize."""
        if "city" in filters or "cities" in filters:
            return None

        candidate = self._extract_location_candidate(query)

        if not candidate:
            return None

        candidate_lower = candidate.lower()

        # A taxonomy phrase such as "gated community" is a feature,
        # not an attempted city.
        if candidate_lower in self.taxonomy_terms:
            return None

        valid_cities = getattr(
            self.validator,
            "valid_cities",
            [],
        )

        valid_city_lookup = {
            str(city).strip().lower()
            for city in valid_cities
        }

        if candidate_lower not in valid_city_lookup:
            return candidate

        return None

    def check_pre_query(self, query):
        """Check answerability before generating or running SQL."""
        if not isinstance(query, str):
            return {
                "answerable": False,
                "message": "The query must be text.",
                "filters": {},
            }

        query = query.strip()

        if not query:
            return {
                "answerable": False,
                "message": "The query is empty.",
                "filters": {},
            }

        if not self._is_real_estate_query(query):
            return {
                "answerable": False,
                "message": (
                    "This does not appear to be "
                    "a real-estate question."
                ),
                "filters": {},
            }

        filters = self.parser.parse(query)

        invalid_city = self._find_invalid_city(
            query,
            filters,
        )

        if invalid_city:
            return {
                "answerable": False,
                "message": (
                    f"City '{invalid_city}' was not found "
                    f"in the listing data."
                ),
                "filters": filters,
            }

        valid, errors = (
            self.validator.validate_query(filters)
        )

        if not valid:
            return {
                "answerable": False,
                "message": (
                    "The query references invalid data: "
                    + "; ".join(errors)
                ),
                "filters": filters,
            }

        return {
            "answerable": True,
            "message": "The query is answerable.",
            "filters": filters,
        }

    def check_post_query(self, results):
        """Check answerability after executing a search."""
        if results is None:
            return {
                "answerable": False,
                "message": "The search returned no results.",
            }

        # Handle pandas DataFrames.
        if hasattr(results, "empty"):
            if results.empty:
                return {
                    "answerable": False,
                    "message": (
                        "No listings match the requested "
                        "criteria."
                    ),
                }

            if hasattr(results, "isnull"):
                if results.isnull().all().all():
                    return {
                        "answerable": False,
                        "message": (
                            "The search returned no "
                            "meaningful listing data."
                        ),
                    }

            return {
                "answerable": True,
                "message": "Matching listings were found.",
            }

        # Handle lists and similar collections.
        try:
            if len(results) == 0:
                return {
                    "answerable": False,
                    "message": (
                        "No listings match the requested "
                        "criteria."
                    ),
                }
        except TypeError:
            return {
                "answerable": False,
                "message": (
                    "The search results are not in a "
                    "recognized format."
                ),
            }

        return {
            "answerable": True,
            "message": "Matching listings were found.",
        }