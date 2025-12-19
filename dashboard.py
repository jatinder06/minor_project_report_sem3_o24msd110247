"""
Streamlit Dashboard for Customer Support Analytics
LLM-Driven Emotional Analytics using Gemini 2.5 Flash Lite
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional
import logging
import os
from dotenv import load_dotenv

from gemini_service import GeminiService
from prompt_builder import PromptBuilder

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DashboardApp:
    """Main dashboard application for sentiment analysis."""

    def __init__(self):
        """Initialize the dashboard application."""
        self.gemini_service = None
        self._initialize_session_state()

    def _initialize_session_state(self):
        """Initialize Streamlit session state variables."""
        if 'analyzed_data' not in st.session_state:
            st.session_state.analyzed_data = None
        if 'raw_data' not in st.session_state:
            st.session_state.raw_data = None
        if 'failed_rows' not in st.session_state:
            st.session_state.failed_rows = []

    def run(self):
        """Main entry point for the Streamlit dashboard."""
        st.set_page_config(
            page_title="Customer Support Analytics",
            page_icon="📊",
            layout="wide"
        )

        self._render_header()
        self._render_sidebar()

        # Main content area with tabs
        if st.session_state.analyzed_data is not None:
            self._render_analysis_tabs()
        else:
            self._render_welcome()

    def _render_header(self):
        """Render the page header."""
        st.title("Customer Support Analytics Dashboard")
        st.markdown("""
        ### LLM-Driven Emotional Analytics for Customer Support
        **Structured Sentiment Scoring and CSAT Correlation using Gemini 2.5 Flash Lite**
        """)
        st.divider()

    def _render_sidebar(self):
        """Render the sidebar with file upload and controls."""
        with st.sidebar:
            st.header("Configuration")

            # API Key input
            api_key = st.text_input(
                "Gemini API Key",
                type="password",
                help="Enter your Gemini API key (or set GEMINI_API_KEY env variable)"
            )

            # Try to initialize service with provided key or env variable
            if api_key:
                try:
                    self.gemini_service = GeminiService(api_key=api_key)
                    st.success("API configured successfully")
                except Exception as e:
                    st.error(f"API configuration failed: {str(e)}")
            elif os.getenv("GEMINI_API_KEY"):
                # Try with environment variable from .env file
                try:
                    self.gemini_service = GeminiService()
                    st.info("Using API key from .env file")
                except Exception as e:
                    st.error(f"Failed to use .env API key: {str(e)}")
            else:
                st.warning("No API key provided. Enter key above or set GEMINI_API_KEY in .env file.")

            st.divider()

            # File upload
            st.header("Data Upload")
            uploaded_file = st.file_uploader(
                "Upload CSV file",
                type=['csv'],
                help="Upload customer support conversation data in CSV format"
            )

            if uploaded_file is not None:
                self._handle_file_upload(uploaded_file)

            # Analysis button
            if st.session_state.raw_data is not None:
                st.divider()
                if st.button("Run Analysis", type="primary", use_container_width=True):
                    self._run_analysis()

                # Retry failed button
                if len(st.session_state.failed_rows) > 0:
                    if st.button("Retry Failed Analyses", use_container_width=True):
                        self._retry_failed()

    def _render_welcome(self):
        """Render welcome message when no data is loaded."""
        st.info("""
        **Welcome to the Customer Support Analytics Dashboard!**

        To get started:
        1. Enter your Gemini API key in the sidebar (or set the GEMINI_API_KEY environment variable)
        2. Upload a CSV file containing customer support conversations
        3. Click "Run Analysis" to analyze the conversations

        **Required CSV format:**
        - `conv_id`: Conversation ID
        - `turn_index`: Turn number in the conversation
        - `role`: 'customer' or 'agent'
        - `text`: Message text
        """)

    def _handle_file_upload(self, uploaded_file):
        """Handle CSV file upload and validation."""
        try:
            df = pd.read_csv(uploaded_file)

            # Validate required columns
            required_cols = ['conv_id', 'turn_index', 'role', 'text']
            missing_cols = [col for col in required_cols if col not in df.columns]

            if missing_cols:
                st.error(f"Missing required columns: {', '.join(missing_cols)}")
                return

            st.session_state.raw_data = df
            st.success(f"Loaded {len(df)} messages from {df['conv_id'].nunique()} conversations")

            # Show preview
            with st.expander("Data Preview"):
                st.dataframe(df.head(10), use_container_width=True)

        except Exception as e:
            st.error(f"Error loading file: {str(e)}")

    def _run_analysis(self):
        """Run sentiment analysis on uploaded conversations."""
        if self.gemini_service is None:
            st.error("Please configure Gemini API key first")
            return

        df = st.session_state.raw_data

        # Group by conversation
        conversations = df.groupby('conv_id').apply(
            lambda x: x.sort_values('turn_index')[['role', 'text']].to_dict('records')
        ).to_dict()

        progress_bar = st.progress(0)
        status_text = st.empty()

        results = []
        failed = []
        total = len(conversations)

        for i, (conv_id, messages) in enumerate(conversations.items()):
            status_text.text(f"Analyzing conversation {i+1}/{total}: {conv_id}")

            # Prepare messages
            formatted_messages = [
                {'role': msg['role'], 'message': msg['text']}
                for msg in messages
            ]

            # Build prompt
            prompt = PromptBuilder.build_analysis_prompt(formatted_messages)

            # Analyze
            scores, duration, error = self.gemini_service.analyze_conversation(prompt)

            if scores:
                results.append({
                    'conversation_id': conv_id,
                    'CustomerSentiment': scores['CustomerSentiment'],
                    'AgentSentiment': scores['AgentSentiment'],
                    'ClosureSentiment': scores['ClosureSentiment'],
                    'ImprovementNeeded': scores['ImprovementNeeded'],
                    'CSAT': scores['CSAT'],
                    'duration': duration
                })
            else:
                failed.append({
                    'conversation_id': conv_id,
                    'error': error,
                    'messages': formatted_messages
                })

            progress_bar.progress((i + 1) / total)

        progress_bar.empty()
        status_text.empty()

        if results:
            st.session_state.analyzed_data = pd.DataFrame(results)
            st.success(f"Successfully analyzed {len(results)} conversations")

        if failed:
            st.session_state.failed_rows = failed
            st.warning(f"{len(failed)} conversations failed. Use 'Retry Failed Analyses' button.")

    def _retry_failed(self):
        """Retry failed analyses."""
        if self.gemini_service is None:
            st.error("Please configure Gemini API key first")
            return

        failed = st.session_state.failed_rows
        progress_bar = st.progress(0)
        status_text = st.empty()

        results = []
        still_failed = []

        for i, item in enumerate(failed):
            status_text.text(f"Retrying {i+1}/{len(failed)}: {item['conversation_id']}")

            prompt = PromptBuilder.build_analysis_prompt(item['messages'])
            scores, duration, error = self.gemini_service.analyze_conversation(prompt)

            if scores:
                results.append({
                    'conversation_id': item['conversation_id'],
                    'CustomerSentiment': scores['CustomerSentiment'],
                    'AgentSentiment': scores['AgentSentiment'],
                    'ClosureSentiment': scores['ClosureSentiment'],
                    'ImprovementNeeded': scores['ImprovementNeeded'],
                    'CSAT': scores['CSAT'],
                    'duration': duration
                })
            else:
                still_failed.append(item)

            progress_bar.progress((i + 1) / len(failed))

        progress_bar.empty()
        status_text.empty()

        if results:
            # Append to existing data
            new_df = pd.DataFrame(results)
            st.session_state.analyzed_data = pd.concat(
                [st.session_state.analyzed_data, new_df],
                ignore_index=True
            )
            st.success(f"Successfully recovered {len(results)} conversations")

        st.session_state.failed_rows = still_failed

        if still_failed:
            st.warning(f"{len(still_failed)} conversations still failed")

    def _render_analysis_tabs(self):
        """Render main analysis tabs."""
        df = st.session_state.analyzed_data

        tab1, tab2, tab3, tab4 = st.tabs([
            "Overview",
            "Distributions",
            "Conversation Details",
            "Insights"
        ])

        with tab1:
            self._render_overview_tab(df)

        with tab2:
            self._render_distributions_tab(df)

        with tab3:
            self._render_details_tab(df)

        with tab4:
            self._render_insights_tab(df)

    def _render_overview_tab(self, df):
        """Render overview statistics and summary table."""
        st.header("Analysis Overview")

        # Key metrics
        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric("Total Conversations", len(df))
        with col2:
            st.metric("Avg CSAT", f"{df['CSAT'].mean():.2f}")
        with col3:
            st.metric("Avg Customer Sentiment", f"{df['CustomerSentiment'].mean():.2f}")
        with col4:
            st.metric("Avg Processing Time", f"{df['duration'].mean():.2f}s")
        with col5:
            low_csat = len(df[df['CSAT'] <= 2])
            st.metric("Low CSAT Count", low_csat, delta=f"-{low_csat}")

        st.divider()

        # Summary table
        st.subheader("All Conversations")

        # Add bright color coding with red, yellow, and green
        def color_score(val):
            if val <= 2:
                # Bright red for poor scores
                return 'background-color: rgba(255, 0, 0, 0.6); color: white; font-weight: bold;'
            elif val == 3:
                # Bright yellow for neutral scores
                return 'background-color: rgba(255, 215, 0, 0.7); color: black; font-weight: bold;'
            elif val >= 4:
                # Bright green for good scores
                return 'background-color: rgba(0, 255, 0, 0.6); color: white; font-weight: bold;'
            return ''

        styled_df = df.style.applymap(
            color_score,
            subset=['CustomerSentiment', 'AgentSentiment', 'ClosureSentiment', 'CSAT']
        )

        st.dataframe(styled_df, use_container_width=True, height=400)

    def _render_distributions_tab(self, df):
        """Render distribution charts."""
        st.header("Score Distributions")

        metrics = ['CustomerSentiment', 'AgentSentiment', 'ClosureSentiment', 'ImprovementNeeded', 'CSAT']

        # Histograms
        col1, col2 = st.columns(2)

        for i, metric in enumerate(metrics):
            with col1 if i % 2 == 0 else col2:
                fig = px.histogram(
                    df,
                    x=metric,
                    nbins=5,
                    title=f"{metric} Distribution",
                    labels={metric: 'Score'},
                    color_discrete_sequence=['#636EFA']
                )
                fig.update_layout(bargap=0.1)
                st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # Box plots
        st.subheader("Score Ranges")

        fig = go.Figure()
        for metric in metrics:
            fig.add_trace(go.Box(y=df[metric], name=metric))

        fig.update_layout(
            title="Score Distributions (Box Plot)",
            yaxis_title="Score",
            showlegend=True
        )
        st.plotly_chart(fig, use_container_width=True)

        # Correlation heatmap
        st.subheader("Score Correlations")
        corr = df[metrics].corr()

        fig = px.imshow(
            corr,
            text_auto='.2f',
            aspect='auto',
            color_continuous_scale='RdBu_r',
            title="Correlation Matrix"
        )
        st.plotly_chart(fig, use_container_width=True)

    def _render_details_tab(self, df):
        """Render individual conversation details."""
        st.header("Conversation Details")

        # Select conversation
        conv_id = st.selectbox(
            "Select Conversation",
            options=df['conversation_id'].tolist()
        )

        if conv_id:
            conv_data = df[df['conversation_id'] == conv_id].iloc[0]

            # Display scores
            st.subheader(f"Scores for {conv_id}")

            col1, col2, col3, col4, col5 = st.columns(5)

            metrics_display = [
                ('CustomerSentiment', '', col1),
                ('AgentSentiment', '', col2),
                ('ClosureSentiment', '', col3),
                ('ImprovementNeeded', '', col4),
                ('CSAT', '', col5)
            ]

            for metric, icon, col in metrics_display:
                with col:
                    value = conv_data[metric]
                    delta_color = "normal"
                    if metric == 'ImprovementNeeded':
                        delta_color = "inverse"

                    st.metric(
                        f"{icon} {metric}",
                        f"{value:.1f}",
                        delta=f"{value - 3:.1f} from neutral"
                    )

            st.divider()

            # Radar chart
            st.subheader("Score Visualization")

            categories = ['Customer\nSentiment', 'Agent\nSentiment', 'Closure\nSentiment',
                         'Improvement\nNeeded', 'CSAT']
            values = [
                conv_data['CustomerSentiment'],
                conv_data['AgentSentiment'],
                conv_data['ClosureSentiment'],
                conv_data['ImprovementNeeded'],
                conv_data['CSAT']
            ]

            fig = go.Figure(data=go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name=conv_id
            ))

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 5])
                ),
                showlegend=True,
                title=f"Sentiment Profile for {conv_id}"
            )

            st.plotly_chart(fig, use_container_width=True)

            # Show original messages if available
            if st.session_state.raw_data is not None:
                st.divider()
                st.subheader("Conversation Messages")

                messages = st.session_state.raw_data[
                    st.session_state.raw_data['conv_id'] == conv_id
                ].sort_values('turn_index')

                for _, msg in messages.iterrows():
                    role_icon = "" if msg['role'] == 'customer' else ""
                    with st.chat_message(msg['role']):
                        st.write(f"{role_icon} **{msg['role'].title()}**")
                        st.write(msg['text'][:500] + "..." if len(msg['text']) > 500 else msg['text'])

    def _render_insights_tab(self, df):
        """Render insights and problem areas."""
        st.header("Key Insights")

        # Low CSAT conversations
        st.subheader("Low CSAT Conversations (Score ≤ 2)")
        low_csat = df[df['CSAT'] <= 2].sort_values('CSAT')

        if len(low_csat) > 0:
            st.dataframe(
                low_csat[['conversation_id', 'CSAT', 'CustomerSentiment', 'ImprovementNeeded']],
                use_container_width=True
            )
        else:
            st.success("No low CSAT conversations found!")

        st.divider()

        # High improvement needed
        st.subheader("High Improvement Needed (Score ≥ 4)")
        high_improvement = df[df['ImprovementNeeded'] >= 4].sort_values('ImprovementNeeded', ascending=False)

        if len(high_improvement) > 0:
            st.dataframe(
                high_improvement[['conversation_id', 'ImprovementNeeded', 'CSAT', 'AgentSentiment']],
                use_container_width=True
            )
        else:
            st.success("No conversations requiring significant improvement!")

        st.divider()

        # Statistics
        st.subheader("Summary Statistics")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Score Averages**")
            st.dataframe(
                df[['CustomerSentiment', 'AgentSentiment', 'ClosureSentiment',
                    'ImprovementNeeded', 'CSAT']].mean().round(2),
                use_container_width=True
            )

        with col2:
            st.write("**Score Standard Deviations**")
            st.dataframe(
                df[['CustomerSentiment', 'AgentSentiment', 'ClosureSentiment',
                    'ImprovementNeeded', 'CSAT']].std().round(2),
                use_container_width=True
            )


def main():
    """Entry point for the dashboard application."""
    app = DashboardApp()
    app.run()


if __name__ == "__main__":
    main()
