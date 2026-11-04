"""Week 6 listing signal extraction."""

import re


class SignalExtractor:
    """Extract structured and free-text signals from listings."""

    def __init__(self, taxonomy, entity_extractor):
        self.extractor = entity_extractor

        # Accept either the complete taxonomy dictionary or its terms list.
        if isinstance(taxonomy, dict):
            self.taxonomy = taxonomy.get("terms", [])
        else:
            self.taxonomy = taxonomy

        self.condition_terms = [
            "updated",
            "remodeled",
            "renovated",
            "move-in ready",
            "new construction",
            "newly built",
            "recently updated",
            "recently renovated",
            "fixer",
            "fixer-upper",
            "as-is",
        ]

        self.financing_terms = [
            "seller financing",
            "owner financing",
            "cash only",
            "lease option",
            "assumable loan",
            "down payment assistance",
            "buyer grant",
            "buyer grants",
        ]

        self.location_terms = [
            "mountain view",
            "ocean view",
            "water view",
            "city view",
            "lake view",
            "golf course view",
            "walking distance",
            "near shopping",
            "near schools",
            "near downtown",
            "close to downtown",
            "freeway access",
            "near public transit",
            "near the beach",
            "close to the beach",
            "waterfront",
            "corner lot",
            "cul-de-sac",
        ]

    def _get_remarks(self, listing_record):
        """Get remarks using the available column name."""
        remarks = listing_record.get("cleaned_remarks")

        if not isinstance(remarks, str):
            remarks = listing_record.get("remarks")

        if not isinstance(remarks, str):
            remarks = listing_record.get("L_Remarks")

        return remarks if isinstance(remarks, str) else ""

    def _get_first_value(self, listing_record, column_names):
        """Return the first usable value among several columns."""
        for column in column_names:
            value = listing_record.get(column)

            if value is None:
                continue

            # Handle NaN because NaN is unequal to itself.
            if isinstance(value, float) and value != value:
                continue

            if value == "":
                continue

            return value

        return None

    def _to_number(self, value, allow_decimal=False):
        """Safely convert a structured field into a number."""
        if value is None:
            return None

        try:
            cleaned = str(value).replace(",", "").strip()

            if allow_decimal:
                return float(cleaned)

            return int(float(cleaned))

        except (TypeError, ValueError):
            return None

    def _extract_entities(self, listing_record, remarks):
        """Combine Week 3 extraction with structured listing fields."""
        entities = self.extractor.extract_all(remarks)

        bedrooms = self._get_first_value(
            listing_record,
            [
                "beds",
                "bedrooms",
                "L_Keyword2",
            ],
        )

        bathrooms = self._get_first_value(
            listing_record,
            [
                "baths",
                "bathrooms",
                "L_Keyword3",
            ],
        )

        price = self._get_first_value(
            listing_record,
            [
                "price",
                "L_SystemPrice",
                "list_price",
            ],
        )

        structured_bedrooms = self._to_number(bedrooms)
        structured_bathrooms = self._to_number(
            bathrooms,
            allow_decimal=True,
        )
        structured_price = self._to_number(price)

        if structured_bedrooms is not None:
            entities["bedrooms"] = structured_bedrooms

        if structured_bathrooms is not None:
            entities["bathrooms"] = structured_bathrooms

        if structured_price is not None:
            entities["price"] = structured_price

        return entities

    def _contains_term(self, text, term):
        """Check for a complete taxonomy term in text."""
        pattern = (
            r"(?<!\w)"
            + re.escape(term)
            + r"(?!\w)"
        )

        return re.search(
            pattern,
            text,
            flags=re.IGNORECASE,
        ) is not None

    def _match_amenities(self, remarks):
        """Match amenity terms from the Week 1 taxonomy."""
        if not remarks:
            return []

        # These categories are handled separately under keywords.
        excluded_categories = {
            "condition",
            "location",
            "utilities",
            "property_type",
            "layout",
        }

        matches = []
        seen = set()

        for item in self.taxonomy:
            if not isinstance(item, dict):
                continue

            term = item.get("term")
            category = item.get("category")

            if not term or not category:
                continue

            if category in excluded_categories:
                continue

            normalized_term = term.lower()

            if (
                normalized_term not in seen
                and self._contains_term(remarks, term)
            ):
                matches.append(
                    {
                        "term": term,
                        "category": category,
                    }
                )
                seen.add(normalized_term)

        return matches

    def _match_terms(self, remarks, terms):
        """Return each keyword found in the remarks."""
        if not remarks:
            return []

        return [
            term
            for term in terms
            if self._contains_term(remarks, term)
        ]

    def _extract_condition(self, remarks):
        """Extract property-condition keywords."""
        return self._match_terms(
            remarks,
            self.condition_terms,
        )

    def _extract_financing(self, remarks):
        """Extract financing-related keywords."""
        return self._match_terms(
            remarks,
            self.financing_terms,
        )

    def _extract_location(self, remarks):
        """Extract location-related keywords."""
        locations = self._match_terms(
            remarks,
            self.location_terms,
        )

        # Also include taxonomy terms categorized as location.
        for item in self.taxonomy:
            if not isinstance(item, dict):
                continue

            term = item.get("term")
            category = item.get("category")

            if (
                term
                and category == "location"
                and term not in locations
                and self._contains_term(remarks, term)
            ):
                locations.append(term)

        return locations

    def extract_signals(self, listing_record):
        """Extract all Week 6 signals from one listing record."""
        remarks = self._get_remarks(listing_record)

        listing_id = self._get_first_value(
            listing_record,
            [
                "L_ListingID",
                "listing_id",
                "id",
            ],
        )

        entities = self._extract_entities(
            listing_record,
            remarks,
        )

        amenities = self._match_amenities(remarks)

        return {
            "listing_id": listing_id,
            "entities": entities,
            "amenities": amenities,
            "keywords": {
                "condition": self._extract_condition(remarks),
                "financing": self._extract_financing(remarks),
                "location": self._extract_location(remarks),
            },
        }