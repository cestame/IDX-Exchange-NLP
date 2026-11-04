"""Combine Week 4 query parsing with Week 7 intent classification."""

from pathlib import Path

from scripts.query_intent_classifier import QueryIntentClassifier
from scripts.query_parser import QueryParser


class QueryUnderstanding:
    """Return structured filters and language-based intent."""

    def __init__(self, model_path=None):
        project_root = Path(__file__).resolve().parents[1]

        if model_path is None:
            model_path = (
                project_root
                / "data"
                / "processed"
                / "query_intent_classifier.joblib"
            )

        self.parser = QueryParser()
        self.classifier = QueryIntentClassifier()
        self.classifier.load(model_path)

    def analyze(self, query):
        """Analyze one real-estate search query."""
        filters = self.parser.parse(query)
        intent_result = (
            self.classifier.predict_with_details(query)
        )

        return {
            "query": query,
            "filters": filters,
            "intent": intent_result["intent"],
            "confidence": intent_result["confidence"],
            "uncertain": intent_result["uncertain"],
            "intent_scores": intent_result["scores"],
        }

    def analyze_with_sql(self, query):
        """Analyze a query and generate parameterized SQL."""
        result = self.analyze(query)

        sql, parameters = self.parser.to_sql(
            result["filters"]
        )

        result["sql"] = sql
        result["parameters"] = parameters

        return result
