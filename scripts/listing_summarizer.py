"""Week 8 extractive listing summarization."""

import math

import nltk


class ListingSummarizer:
    """Create concise summaries of real-estate listings."""

    def _is_missing(self, value):
        """Return True when a value is empty or missing."""
        if value is None:
            return True

        if isinstance(value, float) and math.isnan(value):
            return True

        return str(value).strip() == ""

    def _format_count(self, value):
        """Format 3.0 as 3 while preserving values such as 2.5."""
        if self._is_missing(value):
            return None

        try:
            number = float(value)
        except (TypeError, ValueError):
            return None

        if number.is_integer():
            return str(int(number))

        return str(number)

    def _format_price(self, value):
        """Format a price with a dollar sign and commas."""
        if self._is_missing(value):
            return None

        try:
            return f"${float(value):,.0f}"
        except (TypeError, ValueError):
            return None

    def _get_features(self, signals, limit=2):
        """Select the most useful listing features."""
        if not isinstance(signals, dict):
            return []

        generic_terms = {
            "full bathroom",
            "bathroom",
            "bedroom",
            "additional bedrooms",
            "car garage",
            "floor plan",
            "living space",
            "main level",
            "upper level",
            "everyday living",
            "square feet",
        }

        category_scores = {
            "community_amenities": 5,
            "exterior_features": 5,
            "interior_features": 4,
            "utilities": 3,
            "condition": 3,
            "layout": 2,
            "property_type": 1,
        }

        candidates = []
        seen = set()

        for position, item in enumerate(
            signals.get("amenities", [])
        ):
            if not isinstance(item, dict):
                continue

            term = str(
                item.get("term", "")
            ).strip().lower()

            category = str(
                item.get("category", "")
            ).strip().lower()

            if (
                not term
                or term in generic_terms
                or term in seen
            ):
                continue

            score = category_scores.get(category, 1)

            if len(term.split()) > 1:
                score += 0.25

            candidates.append(
                (score, position, term)
            )

            seen.add(term)

        condition_terms = (
            signals
            .get("keywords", {})
            .get("condition", [])
        )

        for position, term in enumerate(
            condition_terms,
            start=len(candidates),
        ):
            term = str(term).strip().lower()

            if not term or term in seen:
                continue

            candidates.append(
                (3, position, term)
            )

            seen.add(term)

        candidates.sort(
            key=lambda item: (
                -item[0],
                item[1],
            )
        )

        return [
            term
            for _, _, term in candidates[:limit]
        ]

    def _get_location_terms(self, signals):
        """Get location-related terms from Week 6 signals."""
        if not isinstance(signals, dict):
            return []

        terms = (
            signals
            .get("keywords", {})
            .get("location", [])
        )

        results = []
        seen = set()

        for term in terms:
            term = str(term).strip().lower()

            if term and term not in seen:
                results.append(term)
                seen.add(term)

        return results

    def extractive_summary(
        self,
        remarks,
        entities=None,
        features=None,
        location_terms=None,
        num_sentences=2,
    ):
        """Select the highest-scoring original sentences."""
        if not isinstance(remarks, str):
            return ""

        remarks = remarks.strip()

        if not remarks:
            return ""

        entities = entities or {}
        features = features or []
        location_terms = location_terms or []

        sentences = nltk.sent_tokenize(remarks)

        # Remove short promotional fragments when longer
        # sentences are available.
        informative_sentences = [
            sentence
            for sentence in sentences
            if len(sentence.split()) >= 8
        ]

        if informative_sentences:
            sentences = informative_sentences

        if len(sentences) <= num_sentences:
            return " ".join(sentences)

        scored_sentences = []

        for index, sentence in enumerate(sentences):
            sentence_lower = sentence.lower()
            score = 0

            # Opening sentences often introduce the property.
            if index == 0:
                score += 2

            bedrooms = self._format_count(
                entities.get("bedrooms")
            )

            bathrooms = self._format_count(
                entities.get("bathrooms")
            )

            sqft = self._format_count(
                entities.get("sqft")
            )

            if (
                bedrooms is not None
                and bedrooms in sentence
                and "bed" in sentence_lower
            ):
                score += 2

            if (
                bathrooms is not None
                and bathrooms in sentence
                and "bath" in sentence_lower
            ):
                score += 2

            if sqft is not None:
                sentence_without_commas = (
                    sentence.replace(",", "")
                )

                if sqft in sentence_without_commas:
                    score += 1

            for feature in features:
                if feature.lower() in sentence_lower:
                    score += 2

            for location in location_terms:
                if location.lower() in sentence_lower:
                    score += 2

            scored_sentences.append(
                (
                    score,
                    index,
                    sentence,
                )
            )

        selected = sorted(
            scored_sentences,
            key=lambda item: (
                -item[0],
                item[1],
            ),
        )[:num_sentences]

        # Restore selected sentences to their original order.
        selected.sort(
            key=lambda item: item[1]
        )

        return " ".join(
            sentence
            for _, _, sentence in selected
        )

    def _build_facts_sentence(
        self,
        city,
        beds,
        baths,
        price,
    ):
        """Create a sentence containing structured facts."""
        formatted_beds = self._format_count(beds)
        formatted_baths = self._format_count(baths)
        formatted_price = self._format_price(price)

        # Do not produce phrases such as "0 bedrooms."
        if formatted_beds is not None:
            if float(formatted_beds) <= 0:
                formatted_beds = None

        if formatted_baths is not None:
            if float(formatted_baths) <= 0:
                formatted_baths = None

        if self._is_missing(city):
            opening = "This home"
        else:
            opening = (
                f"This {str(city).strip()} home"
            )

        room_details = []

        if formatted_beds is not None:
            bedroom_word = (
                "bedroom"
                if formatted_beds == "1"
                else "bedrooms"
            )

            room_details.append(
                f"{formatted_beds} {bedroom_word}"
            )

        if formatted_baths is not None:
            bathroom_word = (
                "bathroom"
                if formatted_baths == "1"
                else "bathrooms"
            )

            room_details.append(
                f"{formatted_baths} {bathroom_word}"
            )

        if len(room_details) == 2:
            sentence = (
                f"{opening} offers "
                f"{room_details[0]} and "
                f"{room_details[1]}"
            )

        elif len(room_details) == 1:
            sentence = (
                f"{opening} offers "
                f"{room_details[0]}"
            )

        else:
            sentence = opening

        if formatted_price is not None:
            if room_details:
                sentence += (
                    f" for {formatted_price}"
                )
            else:
                sentence += (
                    f" is priced at "
                    f"{formatted_price}"
                )

        return sentence + "."

    def _build_feature_sentence(
        self,
        features,
        location_terms,
    ):
        """Create a sentence describing features or location."""
        if len(features) >= 2:
            return (
                f"Highlights include {features[0]} "
                f"and {features[1]}."
            )

        if len(features) == 1 and location_terms:
            return (
                f"Highlights include {features[0]} "
                f"and {location_terms[0]}."
            )

        if len(features) == 1:
            return (
                f"A notable feature is {features[0]}."
            )

        if location_terms:
            return (
                f"The location offers "
                f"{location_terms[0]}."
            )

        return ""

    def summarize_listing(self, listing, signals):
        """Create a concise two- or three-sentence summary."""
        if not isinstance(listing, dict):
            return ""

        if not isinstance(signals, dict):
            signals = {}

        remarks = listing.get(
            "cleaned_remarks",
            listing.get("remarks", ""),
        )

        if not isinstance(remarks, str):
            remarks = ""

        entities = signals.get(
            "entities",
            {},
        )

        if not isinstance(entities, dict):
            entities = {}

        beds = listing.get("beds")

        if self._is_missing(beds):
            beds = entities.get("bedrooms")

        baths = listing.get("baths")

        if self._is_missing(baths):
            baths = entities.get("bathrooms")

        price = listing.get("price")

        if self._is_missing(price):
            price = entities.get("price")

        city = listing.get("L_City")

        features = self._get_features(
            signals,
            limit=2,
        )

        location_terms = self._get_location_terms(
            signals
        )

        facts_sentence = self._build_facts_sentence(
            city=city,
            beds=beds,
            baths=baths,
            price=price,
        )

        feature_sentence = (
            self._build_feature_sentence(
                features=features,
                location_terms=location_terms,
            )
        )

        selected_sentence = self.extractive_summary(
            remarks=remarks,
            entities=entities,
            features=features,
            location_terms=location_terms,
            num_sentences=1,
        )

        summary_sentences = [
            facts_sentence
        ]

        if feature_sentence:
            summary_sentences.append(
                feature_sentence
            )

        if selected_sentence:
            summary_sentences.append(
                selected_sentence
            )

        return " ".join(
            summary_sentences[:3]
        )