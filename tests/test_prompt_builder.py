"""
Unit tests for prompt_builder module
"""

import pytest
from prompt_builder import PromptBuilder


class TestPromptBuilder:
    """Test cases for PromptBuilder class."""

    def test_build_analysis_prompt_basic(self):
        """Test basic prompt generation."""
        messages = [
            {'role': 'customer', 'message': 'Hello, I have a problem'},
            {'role': 'agent', 'message': 'How can I help you?'}
        ]

        prompt = PromptBuilder.build_analysis_prompt(messages)

        assert 'CUSTOMER: Hello, I have a problem' in prompt
        assert 'AGENT: How can I help you?' in prompt
        assert 'CustomerSentiment' in prompt
        assert 'AgentSentiment' in prompt
        assert 'ClosureSentiment' in prompt
        assert 'ImprovementNeeded' in prompt
        assert 'CSAT' in prompt

    def test_build_analysis_prompt_multi_turn(self):
        """Test prompt with multiple turns."""
        messages = [
            {'role': 'customer', 'message': 'Message 1'},
            {'role': 'agent', 'message': 'Message 2'},
            {'role': 'customer', 'message': 'Message 3'},
            {'role': 'agent', 'message': 'Message 4'}
        ]

        prompt = PromptBuilder.build_analysis_prompt(messages)

        assert 'Message 1' in prompt
        assert 'Message 2' in prompt
        assert 'Message 3' in prompt
        assert 'Message 4' in prompt

    def test_build_analysis_prompt_format(self):
        """Test that prompt contains required sections."""
        messages = [
            {'role': 'customer', 'message': 'Test message'}
        ]

        prompt = PromptBuilder.build_analysis_prompt(messages)

        # Check for required sections
        assert 'expert customer support analyst' in prompt.lower()
        assert '1-5' in prompt
        assert 'JSON' in prompt

    def test_validate_conversation_format_valid(self):
        """Test validation with valid format."""
        messages = [
            {'role': 'customer', 'message': 'Test'},
            {'role': 'agent', 'message': 'Response'}
        ]

        assert PromptBuilder.validate_conversation_format(messages) is True

    def test_validate_conversation_format_invalid_role(self):
        """Test validation with invalid role."""
        messages = [
            {'role': 'invalid', 'message': 'Test'}
        ]

        assert PromptBuilder.validate_conversation_format(messages) is False

    def test_validate_conversation_format_missing_key(self):
        """Test validation with missing keys."""
        messages = [
            {'role': 'customer'}  # Missing 'message'
        ]

        assert PromptBuilder.validate_conversation_format(messages) is False

    def test_validate_conversation_format_empty(self):
        """Test validation with empty list."""
        assert PromptBuilder.validate_conversation_format([]) is False

    def test_validate_conversation_format_not_list(self):
        """Test validation with non-list input."""
        assert PromptBuilder.validate_conversation_format("not a list") is False

    def test_validate_conversation_format_not_dict(self):
        """Test validation with non-dict items."""
        messages = ['not', 'dicts']

        assert PromptBuilder.validate_conversation_format(messages) is False
