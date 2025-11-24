"""
Hugging Face API Helper Module

This module provides a client for interacting with the Hugging Face Inference API.
It handles API authentication, request formatting, and error handling for various
NLP models hosted on Hugging Face.

Educational Note:
- The HuggingFace Inference API allows you to run ML models without hosting them
- Each model has a specific endpoint and expected input/output format
- API tokens are required for authentication and rate limiting
"""

import os
import requests
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class HuggingFaceClient:
    """
    Client for making requests to the Hugging Face Inference API.

    This class abstracts the complexity of API calls and provides a simple
    interface for text analysis tasks using various Hugging Face models.

    Attributes:
        api_token (str): Authentication token for HF API
        base_url (str): Base URL for HF Inference API
        headers (dict): HTTP headers including authorization

    Educational Note:
        This is a good example of the "client pattern" - encapsulating
        API logic in a dedicated class for reusability and maintainability.
    """

    def __init__(self, api_token: Optional[str] = None):
        """
        Initialize the Hugging Face client.

        Args:
            api_token: HF API token. If None, reads from HF_API_TOKEN env var

        Raises:
            ValueError: If no API token is provided or found in environment
        """
        self.api_token = api_token or os.getenv("HF_API_TOKEN")

        if not self.api_token:
            raise ValueError(
                "HF_API_TOKEN not found. Please set it in your .env file or "
                "pass it to the constructor."
            )

        self.base_url = "https://api-inference.huggingface.co/models"
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }

    def query_model(
        self,
        model_name: str,
        inputs: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """
        Send a query to a Hugging Face model.

        Args:
            model_name: Full model name (e.g., "distilbert-base-uncased-finetuned-sst-2-english")
            inputs: Text input to analyze
            parameters: Optional parameters for the model

        Returns:
            Model output (format depends on the model type)

        Raises:
            requests.exceptions.RequestException: If API request fails
            ValueError: If API returns an error response

        Educational Note:
            - This method demonstrates error handling for API calls
            - We use explicit typing hints for better code documentation
            - The method is generic enough to work with different model types
        """
        url = f"{self.base_url}/{model_name}"

        payload = {"inputs": inputs}
        if parameters:
            payload["parameters"] = parameters

        try:
            response = requests.post(
                url,
                headers=self.headers,
                json=payload,
                timeout=30  # 30 second timeout
            )

            # Raise an exception for bad status codes
            response.raise_for_status()

            result = response.json()

            # Check if the API returned an error
            if isinstance(result, dict) and "error" in result:
                raise ValueError(f"HF API Error: {result['error']}")

            return result

        except requests.exceptions.Timeout:
            raise ValueError(
                f"Request to {model_name} timed out. The model might be loading."
            )
        except requests.exceptions.RequestException as e:
            raise ValueError(f"API request failed: {str(e)}")

    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of text (positive/negative).

        Args:
            text: Text to analyze

        Returns:
            dict: Contains 'label' (POSITIVE/NEGATIVE) and 'score' (confidence)

        Educational Note:
            Sentiment analysis is a classification task that determines
            the emotional tone of text. This is useful for:
            - Social media monitoring
            - Customer feedback analysis
            - Product review categorization
        """
        model_name = "distilbert-base-uncased-finetuned-sst-2-english"
        result = self.query_model(model_name, text)

        # HF returns a list with one item for single-label classification
        if isinstance(result, list) and len(result) > 0:
            return result[0][0]  # Get the top prediction

        return result

    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract named entities from text (people, organizations, locations, etc.).

        Args:
            text: Text to analyze

        Returns:
            list: Each entity has 'entity_group', 'word', 'score', 'start', 'end'

        Educational Note:
            Named Entity Recognition (NER) identifies and classifies named entities
            in text. Common entity types:
            - PER (Person): Names of people
            - ORG (Organization): Companies, agencies, institutions
            - LOC (Location): Countries, cities, geographical regions
            - MISC (Miscellaneous): Other entities like events, products
        """
        model_name = "dslim/bert-base-NER"
        result = self.query_model(model_name, text)

        # Group entities and format results
        return result if isinstance(result, list) else []

    def detect_language(self, text: str) -> Dict[str, Any]:
        """
        Detect the language of the input text.

        Args:
            text: Text to analyze

        Returns:
            dict: Contains 'label' (language code) and 'score' (confidence)

        Educational Note:
            Language detection is crucial for:
            - Routing customer support messages
            - Content moderation
            - Automatic translation pipelines
            - Multi-language applications
        """
        model_name = "papluca/xlm-roberta-base-language-detection"
        result = self.query_model(model_name, text)

        # Get the top prediction
        if isinstance(result, list) and len(result) > 0:
            return result[0][0]

        return result

    def classify_emotion(self, text: str) -> List[Dict[str, Any]]:
        """
        Classify the emotion expressed in text.

        Args:
            text: Text to analyze

        Returns:
            list: All emotions with scores (anger, disgust, fear, joy, neutral, sadness, surprise)

        Educational Note:
            Emotion classification goes beyond simple positive/negative sentiment
            to identify specific emotions. This is useful for:
            - Mental health applications
            - Customer service prioritization
            - Content recommendation systems
            - Social media analysis
        """
        model_name = "j-hartmann/emotion-english-distilroberta-base"
        result = self.query_model(model_name, text)

        # Return all emotion scores
        if isinstance(result, list) and len(result) > 0:
            return result[0]

        return result


# Example usage (if run directly)
if __name__ == "__main__":
    """
    This block only runs when the script is executed directly,
    not when imported as a module.

    Educational Note:
        This is a common Python pattern for providing usage examples
        and testing functionality during development.
    """
    try:
        # Initialize client
        client = HuggingFaceClient()

        # Test sentiment analysis
        print("Testing Sentiment Analysis:")
        sentiment = client.analyze_sentiment("I absolutely love this product!")
        print(f"  Result: {sentiment}")

        # Test entity extraction
        print("\nTesting Entity Extraction:")
        entities = client.extract_entities("Apple Inc. was founded by Steve Jobs in California.")
        print(f"  Result: {entities}")

        # Test language detection
        print("\nTesting Language Detection:")
        language = client.detect_language("Bonjour, comment allez-vous?")
        print(f"  Result: {language}")

        # Test emotion classification
        print("\nTesting Emotion Classification:")
        emotion = client.classify_emotion("I'm so excited about this opportunity!")
        print(f"  Result: {emotion}")

    except ValueError as e:
        print(f"Error: {e}")
        print("\nMake sure to:")
        print("1. Create a .env file in the same directory")
        print("2. Add your HF_API_TOKEN=your_token_here")
        print("3. Get a token from https://huggingface.co/settings/tokens")
