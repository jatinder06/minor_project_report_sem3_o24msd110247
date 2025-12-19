"""
Data Processing Utilities
Helper functions for loading and validating conversation data
"""

import pandas as pd
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class DataProcessor:
    """Handles data loading, validation, and preprocessing."""

    @staticmethod
    def load_csv(file_path: str) -> Optional[pd.DataFrame]:
        """
        Load conversation data from CSV file.

        Args:
            file_path: Path to CSV file

        Returns:
            DataFrame if successful, None otherwise
        """
        try:
            df = pd.read_csv(file_path)
            logger.info(f"Loaded {len(df)} rows from {file_path}")
            return df
        except Exception as e:
            logger.error(f"Error loading CSV: {str(e)}")
            return None

    @staticmethod
    def validate_dataframe(df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate that DataFrame has required columns and format.

        Args:
            df: DataFrame to validate

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        # Check required columns
        required_cols = ['conv_id', 'turn_index', 'role', 'text']
        missing_cols = [col for col in required_cols if col not in df.columns]

        if missing_cols:
            errors.append(f"Missing required columns: {', '.join(missing_cols)}")

        if len(errors) > 0:
            return False, errors

        # Validate role values
        valid_roles = {'customer', 'agent'}
        invalid_roles = set(df['role'].unique()) - valid_roles

        if invalid_roles:
            errors.append(f"Invalid role values found: {', '.join(invalid_roles)}")

        # Check for empty messages
        empty_messages = df['text'].isna().sum()
        if empty_messages > 0:
            errors.append(f"Found {empty_messages} empty messages")

        # Check for duplicate turn indices within conversations
        duplicates = df.groupby('conv_id')['turn_index'].apply(
            lambda x: x.duplicated().sum()
        ).sum()

        if duplicates > 0:
            errors.append(f"Found {duplicates} duplicate turn indices")

        if len(errors) > 0:
            return False, errors

        return True, []

    @staticmethod
    def group_by_conversation(df: pd.DataFrame) -> Dict[str, List[Dict]]:
        """
        Group messages by conversation ID.

        Args:
            df: DataFrame with conversation data

        Returns:
            Dictionary mapping conversation IDs to list of messages
        """
        conversations = {}

        for conv_id in df['conv_id'].unique():
            conv_df = df[df['conv_id'] == conv_id].sort_values('turn_index')

            messages = []
            for _, row in conv_df.iterrows():
                messages.append({
                    'role': row['role'],
                    'message': str(row['text'])
                })

            conversations[conv_id] = messages

        logger.info(f"Grouped {len(df)} messages into {len(conversations)} conversations")
        return conversations

    @staticmethod
    def get_conversation_stats(df: pd.DataFrame) -> Dict:
        """
        Get statistics about the conversation dataset.

        Args:
            df: DataFrame with conversation data

        Returns:
            Dictionary with statistics
        """
        stats = {
            'total_messages': len(df),
            'total_conversations': df['conv_id'].nunique(),
            'avg_turns_per_conversation': len(df) / df['conv_id'].nunique(),
            'customer_messages': len(df[df['role'] == 'customer']),
            'agent_messages': len(df[df['role'] == 'agent']),
            'unique_roles': df['role'].nunique()
        }

        # Calculate turn distribution
        turns_per_conv = df.groupby('conv_id').size()
        stats['min_turns'] = turns_per_conv.min()
        stats['max_turns'] = turns_per_conv.max()
        stats['median_turns'] = turns_per_conv.median()

        return stats

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean and normalize text.

        Args:
            text: Text to clean

        Returns:
            Cleaned text
        """
        if pd.isna(text):
            return ""

        # Convert to string
        text = str(text)

        # Remove extra whitespace
        text = ' '.join(text.split())

        return text

    @staticmethod
    def preprocess_dataframe(df: pd.DataFrame) -> pd.DataFrame:
        """
        Preprocess DataFrame before analysis.

        Args:
            df: DataFrame to preprocess

        Returns:
            Preprocessed DataFrame
        """
        df = df.copy()

        # Clean text fields
        df['text'] = df['text'].apply(DataProcessor.clean_text)

        # Normalize role values
        df['role'] = df['role'].str.lower().str.strip()

        # Sort by conversation and turn
        df = df.sort_values(['conv_id', 'turn_index'])

        # Remove completely empty messages
        df = df[df['text'] != ""]

        logger.info(f"Preprocessed DataFrame: {len(df)} messages")
        return df
