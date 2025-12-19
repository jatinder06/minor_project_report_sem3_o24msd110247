"""
Gemini Service Module
Handles all interactions with the Gemini 2.5 Flash Lite API for sentiment analysis.
"""

import os
import json
import time
import logging
from typing import Dict, Optional, Tuple
import google.generativeai as genai

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GeminiService:
    """Wrapper for Gemini API with retry logic and error handling."""

    def __init__(self, api_key: Optional[str] = None, max_retries: int = 3):
        """
        Initialize Gemini service.

        Args:
            api_key: Gemini API key (defaults to GEMINI_API_KEY env var)
            max_retries: Maximum number of retry attempts for failed requests
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")

        self.max_retries = max_retries
        genai.configure(api_key=self.api_key)

        # Configure the model
        self.model = genai.GenerativeModel('gemini-2.5-flash-lite')

        # Generation configuration for consistent JSON output
        self.generation_config = {
            'temperature': 0.1,
            'top_p': 0.8,
            'top_k': 40,
            'max_output_tokens': 2048,
        }

    def analyze_conversation(self, prompt: str) -> Tuple[Optional[Dict], float, Optional[str]]:
        """
        Send prompt to Gemini and parse the response.

        Args:
            prompt: The analysis prompt to send to Gemini

        Returns:
            Tuple of (parsed_scores_dict, duration_seconds, error_message)
            On success: (dict, duration, None)
            On failure: (None, duration, error_message)
        """
        start_time = time.time()

        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(f"Gemini API call attempt {attempt}/{self.max_retries}")

                # Generate content
                response = self.model.generate_content(
                    prompt,
                    generation_config=self.generation_config
                )

                # Extract text from response
                response_text = response.text.strip()
                logger.debug(f"Raw response: {response_text}")

                # Parse JSON
                scores = self._parse_json_response(response_text)

                # Validate scores
                if self._validate_scores(scores):
                    duration = time.time() - start_time
                    logger.info(f"Successfully parsed response in {duration:.2f}s")
                    return scores, duration, None
                else:
                    logger.warning(f"Invalid scores format: {scores}")
                    if attempt < self.max_retries:
                        time.sleep(1 * attempt)  # Exponential backoff
                        continue
                    else:
                        duration = time.time() - start_time
                        return None, duration, "Invalid score format after all retries"

            except json.JSONDecodeError as e:
                logger.error(f"JSON parsing error on attempt {attempt}: {str(e)}")
                if attempt < self.max_retries:
                    time.sleep(1 * attempt)
                    continue
                else:
                    duration = time.time() - start_time
                    return None, duration, f"JSON parsing failed: {str(e)}"

            except Exception as e:
                logger.error(f"API call error on attempt {attempt}: {str(e)}")
                if attempt < self.max_retries:
                    time.sleep(2 * attempt)
                    continue
                else:
                    duration = time.time() - start_time
                    return None, duration, f"API error: {str(e)}"

        duration = time.time() - start_time
        return None, duration, "Max retries exceeded"

    def _parse_json_response(self, response_text: str) -> Dict:
        """
        Parse JSON from Gemini response, handling various formats.

        Args:
            response_text: Raw text response from Gemini

        Returns:
            Parsed dictionary
        """
        # Remove markdown code blocks if present
        text = response_text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]

        text = text.strip()

        # Parse JSON
        return json.loads(text)

    def _validate_scores(self, scores: Dict) -> bool:
        """
        Validate that scores dict has all required fields with valid values.

        Args:
            scores: Dictionary of sentiment scores

        Returns:
            True if valid, False otherwise
        """
        required_fields = [
            'CustomerSentiment',
            'AgentSentiment',
            'ClosureSentiment',
            'ImprovementNeeded',
            'CSAT'
        ]

        if not isinstance(scores, dict):
            return False

        for field in required_fields:
            if field not in scores:
                return False

            value = scores[field]
            if not isinstance(value, (int, float)):
                return False

            if not (1 <= value <= 5):
                return False

        return True

    def batch_analyze(self, prompts: list) -> list:
        """
        Analyze multiple conversations in batch.

        Args:
            prompts: List of prompts to analyze

        Returns:
            List of tuples (scores, duration, error) for each prompt
        """
        results = []
        for i, prompt in enumerate(prompts):
            logger.info(f"Processing conversation {i+1}/{len(prompts)}")
            result = self.analyze_conversation(prompt)
            results.append(result)

        return results
