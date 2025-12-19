"""
Unit tests for data_processor module
"""

import pytest
import pandas as pd
from data_processor import DataProcessor


class TestDataProcessor:
    """Test cases for DataProcessor class."""

    def test_validate_dataframe_valid(self):
        """Test validation with valid DataFrame."""
        df = pd.DataFrame({
            'conv_id': ['C001', 'C001'],
            'turn_index': [0, 1],
            'role': ['customer', 'agent'],
            'text': ['Hello', 'Hi there']
        })

        is_valid, errors = DataProcessor.validate_dataframe(df)
        assert is_valid is True
        assert len(errors) == 0

    def test_validate_dataframe_missing_columns(self):
        """Test validation with missing columns."""
        df = pd.DataFrame({
            'conv_id': ['C001'],
            'role': ['customer']
            # Missing turn_index and text
        })

        is_valid, errors = DataProcessor.validate_dataframe(df)
        assert is_valid is False
        assert len(errors) > 0
        assert 'Missing required columns' in errors[0]

    def test_validate_dataframe_invalid_role(self):
        """Test validation with invalid role."""
        df = pd.DataFrame({
            'conv_id': ['C001'],
            'turn_index': [0],
            'role': ['invalid_role'],
            'text': ['Hello']
        })

        is_valid, errors = DataProcessor.validate_dataframe(df)
        assert is_valid is False
        assert any('Invalid role' in err for err in errors)

    def test_group_by_conversation(self):
        """Test grouping messages by conversation."""
        df = pd.DataFrame({
            'conv_id': ['C001', 'C001', 'C002'],
            'turn_index': [0, 1, 0],
            'role': ['customer', 'agent', 'customer'],
            'text': ['Message 1', 'Message 2', 'Message 3']
        })

        conversations = DataProcessor.group_by_conversation(df)

        assert len(conversations) == 2
        assert 'C001' in conversations
        assert 'C002' in conversations
        assert len(conversations['C001']) == 2
        assert len(conversations['C002']) == 1
        assert conversations['C001'][0]['message'] == 'Message 1'

    def test_get_conversation_stats(self):
        """Test conversation statistics calculation."""
        df = pd.DataFrame({
            'conv_id': ['C001', 'C001', 'C002', 'C002', 'C002'],
            'turn_index': [0, 1, 0, 1, 2],
            'role': ['customer', 'agent', 'customer', 'agent', 'customer'],
            'text': ['A', 'B', 'C', 'D', 'E']
        })

        stats = DataProcessor.get_conversation_stats(df)

        assert stats['total_messages'] == 5
        assert stats['total_conversations'] == 2
        assert stats['customer_messages'] == 3
        assert stats['agent_messages'] == 2
        assert stats['min_turns'] == 2
        assert stats['max_turns'] == 3

    def test_clean_text(self):
        """Test text cleaning."""
        assert DataProcessor.clean_text("  hello   world  ") == "hello world"
        assert DataProcessor.clean_text("hello\n\nworld") == "hello world"
        assert DataProcessor.clean_text("") == ""
        assert DataProcessor.clean_text(None) == ""

    def test_preprocess_dataframe(self):
        """Test DataFrame preprocessing."""
        df = pd.DataFrame({
            'conv_id': ['C001', 'C001'],
            'turn_index': [1, 0],  # Out of order
            'role': ['CUSTOMER  ', 'agent'],  # Mixed case and whitespace
            'text': ['  Hello  ', 'Hi there']
        })

        processed = DataProcessor.preprocess_dataframe(df)

        # Check text is cleaned
        assert processed.iloc[0]['text'] == 'Hi there'
        assert processed.iloc[1]['text'] == 'Hello'

        # Check roles are normalized
        assert all(processed['role'].isin(['customer', 'agent']))

        # Check sorting
        assert processed.iloc[0]['turn_index'] == 0
        assert processed.iloc[1]['turn_index'] == 1
