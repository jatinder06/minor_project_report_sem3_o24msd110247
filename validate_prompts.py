#!/usr/bin/env python3
"""
Prompt Validation Tool
Tests the Gemini prompts against a validation dataset with expected scores
"""

import pandas as pd
import os
from typing import Dict, List, Tuple
from dotenv import load_dotenv

from gemini_service import GeminiService
from prompt_builder import PromptBuilder
from data_processor import DataProcessor

# Load environment variables
load_dotenv()


class PromptValidator:
    """Validates prompt performance against expected outcomes."""

    def __init__(self, validation_file: str = "validation_dataset.csv"):
        """
        Initialize the validator.

        Args:
            validation_file: Path to validation CSV file
        """
        self.validation_file = validation_file
        self.gemini_service = GeminiService()
        self.results = []

    def load_validation_data(self) -> pd.DataFrame:
        """Load validation dataset."""
        df = pd.read_csv(self.validation_file)
        print(f"Loaded {len(df)} validation messages from {df['conv_id'].nunique()} conversations")
        return df

    def run_validation(self) -> pd.DataFrame:
        """
        Run validation on all conversations.

        Returns:
            DataFrame with results and comparison to expected values
        """
        df = self.load_validation_data()

        # Group by conversation
        conversations = DataProcessor.group_by_conversation(df)

        print("\nRunning validation...\n")

        for conv_id, messages in conversations.items():
            print(f"Validating {conv_id}...")

            # Get expected scores for this conversation (from last message)
            conv_data = df[df['conv_id'] == conv_id].iloc[-1]
            expected = {
                'CustomerSentiment': conv_data['expected_customer_sentiment'],
                'AgentSentiment': conv_data['expected_agent_sentiment'],
                'ClosureSentiment': conv_data['expected_closure_sentiment'],
                'ImprovementNeeded': conv_data['expected_improvement_needed'],
                'CSAT': conv_data['expected_csat']
            }

            # Build prompt and analyze
            prompt = PromptBuilder.build_analysis_prompt(messages)
            scores, duration, error = self.gemini_service.analyze_conversation(prompt)

            if scores:
                result = {
                    'conversation_id': conv_id,
                    'test_scenario': conv_data['test_scenario'],
                    **self._calculate_metrics(scores, expected, duration)
                }
                self.results.append(result)
                self._print_result(conv_id, result)
            else:
                print(f"  ERROR: {error}\n")

        return pd.DataFrame(self.results)

    def _calculate_metrics(self, actual: Dict, expected: Dict, duration: float) -> Dict:
        """Calculate comparison metrics."""
        metrics = {
            'duration': duration
        }

        for metric in ['CustomerSentiment', 'AgentSentiment', 'ClosureSentiment',
                       'ImprovementNeeded', 'CSAT']:
            actual_val = actual[metric]
            expected_val = expected[metric]

            metrics[f'actual_{metric}'] = actual_val
            metrics[f'expected_{metric}'] = expected_val
            metrics[f'diff_{metric}'] = abs(actual_val - expected_val)
            metrics[f'within_1_{metric}'] = abs(actual_val - expected_val) <= 1

        # Calculate average absolute error
        total_diff = sum(metrics[f'diff_{m}'] for m in ['CustomerSentiment', 'AgentSentiment',
                         'ClosureSentiment', 'ImprovementNeeded', 'CSAT'])
        metrics['avg_absolute_error'] = total_diff / 5

        # Calculate accuracy (within 1 point)
        accuracy = sum(metrics[f'within_1_{m}'] for m in ['CustomerSentiment', 'AgentSentiment',
                       'ClosureSentiment', 'ImprovementNeeded', 'CSAT']) / 5
        metrics['accuracy_within_1'] = accuracy

        return metrics

    def _print_result(self, conv_id: str, result: Dict):
        """Print formatted result."""
        print(f"  Scenario: {result['test_scenario']}")
        print(f"  Avg Error: {result['avg_absolute_error']:.2f}")
        print(f"  Accuracy: {result['accuracy_within_1']*100:.0f}% (within 1 point)")

        metrics = ['CustomerSentiment', 'AgentSentiment', 'ClosureSentiment',
                   'ImprovementNeeded', 'CSAT']

        for metric in metrics:
            actual = result[f'actual_{metric}']
            expected = result[f'expected_{metric}']
            diff = result[f'diff_{metric}']
            status = "✓" if diff <= 1 else "✗"
            print(f"    {metric:20s}: {actual:.1f} (expected {expected:.1f}) diff={diff:.1f} {status}")

        print()

    def generate_report(self, results_df: pd.DataFrame):
        """Generate summary report."""
        print("\n" + "="*70)
        print("VALIDATION REPORT")
        print("="*70)

        print(f"\nTotal Conversations Tested: {len(results_df)}")
        print(f"Average Processing Time: {results_df['duration'].mean():.2f}s")
        print(f"\nOverall Average Absolute Error: {results_df['avg_absolute_error'].mean():.2f}")
        print(f"Overall Accuracy (within 1 point): {results_df['accuracy_within_1'].mean()*100:.1f}%")

        print("\n" + "-"*70)
        print("Per-Metric Performance:")
        print("-"*70)

        metrics = ['CustomerSentiment', 'AgentSentiment', 'ClosureSentiment',
                   'ImprovementNeeded', 'CSAT']

        for metric in metrics:
            avg_error = results_df[f'diff_{metric}'].mean()
            accuracy = results_df[f'within_1_{metric}'].mean() * 100
            print(f"{metric:20s}: Avg Error={avg_error:.2f}, Accuracy={accuracy:.1f}%")

        print("\n" + "-"*70)
        print("Performance by Scenario:")
        print("-"*70)

        scenario_stats = results_df.groupby('test_scenario').agg({
            'avg_absolute_error': 'mean',
            'accuracy_within_1': 'mean'
        }).round(2)

        for scenario, row in scenario_stats.iterrows():
            print(f"{scenario:35s}: Error={row['avg_absolute_error']:.2f}, "
                  f"Accuracy={row['accuracy_within_1']*100:.0f}%")

        print("\n" + "-"*70)
        print("Conversations with High Error (>1.5):")
        print("-"*70)

        high_error = results_df[results_df['avg_absolute_error'] > 1.5]
        if len(high_error) > 0:
            for _, row in high_error.iterrows():
                print(f"  {row['conversation_id']}: {row['test_scenario']} "
                      f"(error={row['avg_absolute_error']:.2f})")
        else:
            print("  None! All predictions are accurate.")

        print("\n" + "="*70)

    def save_results(self, results_df: pd.DataFrame, output_file: str = "validation_results.csv"):
        """Save detailed results to CSV."""
        results_df.to_csv(output_file, index=False)
        print(f"\nDetailed results saved to: {output_file}")


def main():
    """Run validation."""
    print("="*70)
    print("GEMINI PROMPT VALIDATION TOOL")
    print("="*70)
    print()

    validator = PromptValidator()

    # Run validation
    results_df = validator.run_validation()

    # Generate report
    validator.generate_report(results_df)

    # Save results
    validator.save_results(results_df)

    # Provide recommendations
    print("\nRECOMMENDATIONS:")
    print("-"*70)

    avg_error = results_df['avg_absolute_error'].mean()
    accuracy = results_df['accuracy_within_1'].mean() * 100

    if avg_error < 0.5 and accuracy > 90:
        print("✓ EXCELLENT: Prompts are well-tuned and performing accurately.")
    elif avg_error < 1.0 and accuracy > 80:
        print("✓ GOOD: Prompts are performing well. Minor adjustments may improve accuracy.")
    elif avg_error < 1.5 and accuracy > 70:
        print("⚠ FAIR: Prompts need refinement. Review high-error scenarios.")
    else:
        print("✗ POOR: Prompts need significant improvement. Review and revise.")

    print("\nNext Steps:")
    if avg_error >= 1.0:
        print("1. Review high-error conversations in validation_results.csv")
        print("2. Analyze common patterns in failed scenarios")
        print("3. Adjust prompt wording and scoring guidelines in prompt_builder.py")
        print("4. Re-run validation to verify improvements")
    else:
        print("1. Prompts are performing well!")
        print("2. You can proceed with full dataset analysis")
        print("3. Monitor results for any edge cases")

    print("\n" + "="*70)


if __name__ == "__main__":
    main()
