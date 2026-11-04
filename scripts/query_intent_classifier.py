"""Week 7 search-query intent classifier."""

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


class QueryIntentClassifier:
    """Classify a real-estate query using its language."""

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=500,
            ngram_range=(1, 2),
            lowercase=True,
        )

        self.model = LogisticRegression(
            max_iter=1000,
            random_state=42,
        )

    def train(self, queries, labels):
        """Train the vectorizer and classification model."""
        features = self.vectorizer.fit_transform(queries)
        self.model.fit(features, labels)

    def predict(self, query):
        """Return the predicted intent and confidence score."""
        features = self.vectorizer.transform([query])
        probabilities = self.model.predict_proba(features)[0]

        best_index = int(np.argmax(probabilities))
        intent = self.model.classes_[best_index]
        confidence = float(probabilities[best_index])

        return intent, confidence

    def predict_with_details(self, query):
        """Return the prediction and every class probability."""
        features = self.vectorizer.transform([query])
        probabilities = self.model.predict_proba(features)[0]

        scores = {
            label: float(probability)
            for label, probability in zip(
                self.model.classes_,
                probabilities,
            )
        }

        intent = max(scores, key=scores.get)

        return {
            "query": query,
            "intent": intent,
            "confidence": scores[intent],
            "scores": scores,
            "uncertain": scores[intent] < 0.60,
        }

    def save(self, file_path):
        """Save the trained classifier."""
        joblib.dump(
            {
                "vectorizer": self.vectorizer,
                "model": self.model,
            },
            file_path,
        )

    def load(self, file_path):
        """Load a previously trained classifier."""
        saved = joblib.load(file_path)

        self.vectorizer = saved["vectorizer"]
        self.model = saved["model"]

