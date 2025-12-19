"""
Prompt Builder Module
Constructs structured prompts for Gemini API to analyze customer support conversations.
"""

from typing import List, Dict


class PromptBuilder:
    """Builds prompts for sentiment analysis using Gemini API."""

    @staticmethod
    def build_analysis_prompt(conversation_messages: List[Dict[str, str]]) -> str:
        """
        Constructs a structured prompt for Gemini to analyze a conversation.

        Args:
            conversation_messages: List of message dicts with 'role' and 'message' keys

        Returns:
            Formatted prompt string for Gemini API
        """
        conversation_text = "\n".join([
            f"{msg['role'].upper()}: {msg['message']}"
            for msg in conversation_messages
        ])

        prompt = f"""You are an expert customer support analyst. Your task is to analyze the following customer-agent conversation and provide structured sentiment scores.

**Conversation:**
{conversation_text}

**Instructions:**
Analyze the conversation carefully and provide scores for the following 5 metrics on a scale of 1-5:

1. **CustomerSentiment** (1-5): The customer's emotional state by the END of the conversation
   - Focus on the FINAL sentiment, not the average throughout
   - 1 = Very negative/frustrated at the end
   - 2 = Somewhat negative/dissatisfied at the end
   - 3 = Neutral at the end
   - 4 = Somewhat positive/satisfied at the end
   - 5 = Very positive/delighted at the end

2. **AgentSentiment** (1-5): The agent's professionalism and helpfulness throughout
   - Evaluate the agent's tone, responsiveness, and solution quality
   - 1 = Unprofessional, rude, or very unhelpful
   - 2 = Below average professionalism or helpfulness
   - 3 = Adequate but basic service
   - 4 = Professional and helpful
   - 5 = Exceptional professionalism and very helpful

3. **ClosureSentiment** (1-5): How well the issue was resolved and conversation concluded
   - Consider if the problem was solved and if the customer seems satisfied with the outcome
   - 1 = Issue unresolved, poor or abrupt ending
   - 2 = Partially resolved or weak closure
   - 3 = Issue somewhat resolved, adequate closure
   - 4 = Issue mostly resolved, good closure
   - 5 = Issue fully resolved, excellent closure with customer confirmation

4. **ImprovementNeeded** (1-5): How much the agent/process needs improvement
   - Evaluate what went wrong and how much better it could have been
   - 1 = Excellent interaction, minimal to no improvement needed
   - 2 = Good interaction, minor improvements would help
   - 3 = Acceptable but notable improvements needed
   - 4 = Poor interaction, significant improvements required
   - 5 = Very poor interaction, major improvements urgently needed

5. **CSAT** (1-5): Predicted Customer Satisfaction Score based on the entire interaction
   - Consider the final outcome from the customer's perspective
   - 1 = Very dissatisfied, likely to complain
   - 2 = Dissatisfied, problem not well handled
   - 3 = Neutral, issue addressed but not impressed
   - 4 = Satisfied, problem well handled
   - 5 = Very satisfied, exceeded expectations

**IMPORTANT:** Respond with ONLY a valid JSON object in this exact format. Do not include any other text, explanations, or markdown formatting:

{{
  "CustomerSentiment": <1-5>,
  "AgentSentiment": <1-5>,
  "ClosureSentiment": <1-5>,
  "ImprovementNeeded": <1-5>,
  "CSAT": <1-5>
}}"""

        return prompt

    @staticmethod
    def validate_conversation_format(conversation_messages: List[Dict[str, str]]) -> bool:
        """
        Validates that conversation messages have the required format.

        Args:
            conversation_messages: List of message dictionaries

        Returns:
            True if format is valid, False otherwise
        """
        if not conversation_messages or not isinstance(conversation_messages, list):
            return False

        for msg in conversation_messages:
            if not isinstance(msg, dict):
                return False
            if 'role' not in msg or 'message' not in msg:
                return False
            if msg['role'] not in ['customer', 'agent']:
                return False

        return True
