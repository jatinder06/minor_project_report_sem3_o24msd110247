"""
Unit tests for gemini_service module
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import json

from gemini_service import GeminiService


class TestGeminiService:
    """Test cases for GeminiService class."""

    def test_init_with_api_key(self):
        """Test initialization with API key."""
        with patch('gemini_service.genai.configure'):
            with patch('gemini_service.genai.GenerativeModel'):
                service = GeminiService(api_key="test_key")
                assert service.api_key == "test_key"
                assert service.max_retries == 3

    def test_init_without_api_key(self):
        """Test initialization without API key raises error."""
        with patch.dict('os.environ', {}, clear=True):
            with pytest.raises(ValueError, match="GEMINI_API_KEY not found"):
                GeminiService()

    def test_init_with_env_var(self):
        """Test initialization with environment variable."""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'env_key'}):
            with patch('gemini_service.genai.configure'):
                with patch('gemini_service.genai.GenerativeModel'):
                    service = GeminiService()
                    assert service.api_key == "env_key"

    def test_parse_json_response_clean(self):
        """Test parsing clean JSON."""
        with patch('gemini_service.genai.configure'):
            with patch('gemini_service.genai.GenerativeModel'):
                service = GeminiService(api_key="test")

                response = '{"CustomerSentiment": 4}'
                result = service._parse_json_response(response)

                assert result == {"CustomerSentiment": 4}

    def test_parse_json_response_with_markdown(self):
        """Test parsing JSON with markdown code blocks."""
        with patch('gemini_service.genai.configure'):
            with patch('gemini_service.genai.GenerativeModel'):
                service = GeminiService(api_key="test")

                response = '```json\n{"CustomerSentiment": 4}\n```'
                result = service._parse_json_response(response)

                assert result == {"CustomerSentiment": 4}

    def test_parse_json_response_with_code_block(self):
        """Test parsing JSON with generic code blocks."""
        with patch('gemini_service.genai.configure'):
            with patch('gemini_service.genai.GenerativeModel'):
                service = GeminiService(api_key="test")

                response = '```\n{"CustomerSentiment": 4}\n```'
                result = service._parse_json_response(response)

                assert result == {"CustomerSentiment": 4}

    def test_validate_scores_valid(self):
        """Test validation with valid scores."""
        with patch('gemini_service.genai.configure'):
            with patch('gemini_service.genai.GenerativeModel'):
                service = GeminiService(api_key="test")

                scores = {
                    'CustomerSentiment': 4,
                    'AgentSentiment': 3,
                    'ClosureSentiment': 5,
                    'ImprovementNeeded': 2,
                    'CSAT': 4
                }

                assert service._validate_scores(scores) is True

    def test_validate_scores_missing_field(self):
        """Test validation with missing field."""
        with patch('gemini_service.genai.configure'):
            with patch('gemini_service.genai.GenerativeModel'):
                service = GeminiService(api_key="test")

                scores = {
                    'CustomerSentiment': 4,
                    'AgentSentiment': 3
                    # Missing other fields
                }

                assert service._validate_scores(scores) is False

    def test_validate_scores_out_of_range(self):
        """Test validation with out of range values."""
        with patch('gemini_service.genai.configure'):
            with patch('gemini_service.genai.GenerativeModel'):
                service = GeminiService(api_key="test")

                scores = {
                    'CustomerSentiment': 6,  # Out of range
                    'AgentSentiment': 3,
                    'ClosureSentiment': 5,
                    'ImprovementNeeded': 2,
                    'CSAT': 4
                }

                assert service._validate_scores(scores) is False

    def test_validate_scores_invalid_type(self):
        """Test validation with invalid type."""
        with patch('gemini_service.genai.configure'):
            with patch('gemini_service.genai.GenerativeModel'):
                service = GeminiService(api_key="test")

                scores = {
                    'CustomerSentiment': "four",  # String instead of number
                    'AgentSentiment': 3,
                    'ClosureSentiment': 5,
                    'ImprovementNeeded': 2,
                    'CSAT': 4
                }

                assert service._validate_scores(scores) is False

    def test_validate_scores_not_dict(self):
        """Test validation with non-dict input."""
        with patch('gemini_service.genai.configure'):
            with patch('gemini_service.genai.GenerativeModel'):
                service = GeminiService(api_key="test")

                assert service._validate_scores("not a dict") is False
                assert service._validate_scores([1, 2, 3]) is False

    @patch('gemini_service.genai.GenerativeModel')
    @patch('gemini_service.genai.configure')
    def test_analyze_conversation_success(self, mock_configure, mock_model_class):
        """Test successful conversation analysis."""
        # Mock the model response
        mock_response = Mock()
        mock_response.text = json.dumps({
            'CustomerSentiment': 4,
            'AgentSentiment': 3,
            'ClosureSentiment': 5,
            'ImprovementNeeded': 2,
            'CSAT': 4
        })

        mock_model = Mock()
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model

        service = GeminiService(api_key="test")

        scores, duration, error = service.analyze_conversation("test prompt")

        assert scores is not None
        assert scores['CustomerSentiment'] == 4
        assert duration > 0
        assert error is None

    @patch('gemini_service.genai.GenerativeModel')
    @patch('gemini_service.genai.configure')
    def test_analyze_conversation_json_error(self, mock_configure, mock_model_class):
        """Test handling of JSON parsing errors."""
        # Mock the model response with invalid JSON
        mock_response = Mock()
        mock_response.text = "This is not JSON"

        mock_model = Mock()
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model

        service = GeminiService(api_key="test", max_retries=1)

        scores, duration, error = service.analyze_conversation("test prompt")

        assert scores is None
        assert duration > 0
        assert "JSON parsing failed" in error

    @patch('gemini_service.genai.GenerativeModel')
    @patch('gemini_service.genai.configure')
    def test_analyze_conversation_api_error(self, mock_configure, mock_model_class):
        """Test handling of API errors."""
        mock_model = Mock()
        mock_model.generate_content.side_effect = Exception("API Error")
        mock_model_class.return_value = mock_model

        service = GeminiService(api_key="test", max_retries=1)

        scores, duration, error = service.analyze_conversation("test prompt")

        assert scores is None
        assert duration > 0
        assert "API error" in error

    @patch('gemini_service.genai.GenerativeModel')
    @patch('gemini_service.genai.configure')
    def test_batch_analyze(self, mock_configure, mock_model_class):
        """Test batch analysis of multiple conversations."""
        mock_response = Mock()
        mock_response.text = json.dumps({
            'CustomerSentiment': 4,
            'AgentSentiment': 3,
            'ClosureSentiment': 5,
            'ImprovementNeeded': 2,
            'CSAT': 4
        })

        mock_model = Mock()
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model

        service = GeminiService(api_key="test")

        prompts = ["prompt1", "prompt2", "prompt3"]
        results = service.batch_analyze(prompts)

        assert len(results) == 3
        assert all(scores is not None for scores, _, _ in results)
