# Dashboard User Guide

## Getting Started with the Streamlit Dashboard

This guide explains how to use the Customer Support Analytics Dashboard to analyze customer-agent conversations and interpret the results.

## Launching the Dashboard

Start the application with:

```bash
streamlit run main.py
```

The dashboard will open in your browser at `http://localhost:8501`

## Dashboard Layout

The dashboard consists of two main areas:

### 1. Sidebar (Left Panel)

**Configuration Section**
- **API Key Input**: Enter your Gemini API key or set it in the `.env` file
- **File Upload**: Upload CSV files containing conversation data
- **Analysis Controls**: Buttons to run analysis or retry failed conversations
- **Status Information**: Displays API configuration status and uploaded file details

### 2. Main Content Area (Four Tabs)

The main area contains four analysis tabs that become available after running analysis.

---

## Tab 1: Overview

**Purpose**: Provides a high-level summary of all analyzed conversations.

### Top Metrics Panel

Displays five key performance indicators:

1. **Total Conversations**: Number of conversations analyzed
2. **Avg CSAT**: Average Customer Satisfaction Score across all conversations
3. **Avg Customer Sentiment**: Average final customer emotional state
4. **Avg Processing Time**: Average API processing time per conversation
5. **Low CSAT Count**: Number of conversations with poor satisfaction (≤2)

### All Conversations Table

A comprehensive table showing all analyzed conversations with:

- **conversation_id**: Unique identifier for each conversation
- **CustomerSentiment**: Customer's emotional state at conversation end (1-5)
- **AgentSentiment**: Agent's professionalism and helpfulness (1-5)
- **ClosureSentiment**: Quality of issue resolution (1-5)
- **ImprovementNeeded**: Areas requiring enhancement (1-5, lower is better)
- **CSAT**: Predicted customer satisfaction (1-5)
- **duration**: Processing time in seconds

**Color Coding**:
- **Bright Red (Bold)**: Scores ≤2 indicating problems
- **Bright Green (Bold)**: Scores ≥4 indicating excellence
- **No Color**: Neutral scores (3)

**Usage Tips**:
- Quickly identify problem conversations by looking for red cells
- Sort columns by clicking headers
- Focus on rows with multiple red scores for urgent attention

---

## Tab 2: Distributions

**Purpose**: Visualizes score distributions and correlations across all conversations.

### Histogram Charts (Top Section)

Five individual histograms showing frequency distribution for each metric:

- **CustomerSentiment Distribution**: How customer emotions cluster
- **AgentSentiment Distribution**: Agent performance patterns
- **ClosureSentiment Distribution**: Resolution quality patterns
- **ImprovementNeeded Distribution**: Service quality patterns
- **CSAT Distribution**: Overall satisfaction patterns

**Interpretation**:
- **Left-skewed** (bars on right): Generally positive scores
- **Right-skewed** (bars on left): Generally negative scores
- **Center-clustered**: Most scores are neutral
- **Bimodal**: Two distinct groups (e.g., very good or very bad)

### Box Plot (Middle Section)

**Score Ranges** visualization showing:
- **Box**: Middle 50% of scores (25th to 75th percentile)
- **Line in box**: Median score
- **Whiskers**: Typical range of scores
- **Dots**: Outlier conversations

**Usage**:
- Compare variability across metrics
- Identify which metrics have most inconsistency
- Spot outlier conversations requiring investigation

### Correlation Matrix (Bottom Section)

**Correlation Matrix** heatmap showing relationships between metrics:

- **Red colors**: Negative correlation (one increases, other decreases)
- **Blue colors**: Positive correlation (both move together)
- **Numbers**: Correlation coefficients (-1 to +1)

**Expected Patterns**:
- CSAT should correlate positively with CustomerSentiment
- ImprovementNeeded should correlate negatively with other metrics
- AgentSentiment should correlate with ClosureSentiment

**Usage**:
- Identify which factors most influence CSAT
- Understand relationships between service quality and outcomes
- Validate that metrics behave as expected

---

## Tab 3: Conversation Details

**Purpose**: Deep dive into individual conversations with visual analysis.

### Conversation Selector

Dropdown menu to select any conversation by ID.

### Score Metrics Row

Five metric cards displaying:
- **Metric name**: e.g., CustomerSentiment
- **Current score**: The actual score (1-5)
- **Delta from neutral**: Difference from score of 3

**Interpretation**:
- **Positive delta**: Above neutral (generally good)
- **Negative delta**: Below neutral (generally problematic)
- For ImprovementNeeded, negative delta is good (less improvement needed)

### Radar Chart (Sentiment Profile)

**Five-axis radar visualization** showing:
- All five metrics plotted on a pentagon
- Each axis ranges from 0 (center) to 5 (outer edge)
- Filled area shows the conversation's profile

**Reading the Chart**:
- **Larger filled area**: Generally better performance
- **Balanced shape**: Consistent scores across metrics
- **Spikes**: Standout performance in specific areas
- **Dips**: Problem areas requiring attention

**Profile Types**:
- **Large pentagon**: Excellent conversation (4-5 on all metrics)
- **Small pentagon**: Poor conversation (1-2 on all metrics)
- **Irregular shape**: Mixed performance with specific issues

### Conversation Messages (Bottom Section)

If raw data is available, displays the full conversation:

- **Customer messages**: Shown with customer icon
- **Agent messages**: Shown with agent icon
- **Sequential order**: Messages shown in turn_index order
- **Full text**: Complete message content (truncated if >500 characters)

**Usage**:
- Understand context behind the scores
- Identify specific problematic exchanges
- Learn from successful interactions
- Validate that AI scoring matches human judgment

---

## Tab 4: Insights

**Purpose**: Highlights problem areas and provides actionable intelligence.

### Low CSAT Conversations

**Table showing conversations with CSAT ≤ 2**

Columns displayed:
- **conversation_id**: Identifier for follow-up
- **CSAT**: Customer satisfaction score
- **CustomerSentiment**: Final emotional state
- **ImprovementNeeded**: How much enhancement required

**Actions**:
- Review these conversations in the Details tab
- Identify common patterns (agent behavior, issue types)
- Prioritize for training or process improvement
- Track improvement over time by re-analyzing periodically

### High Improvement Needed

**Table showing conversations with ImprovementNeeded ≥ 4**

Columns displayed:
- **conversation_id**: Identifier
- **ImprovementNeeded**: Severity of issues
- **CSAT**: Impact on satisfaction
- **AgentSentiment**: Agent performance level

**Actions**:
- Compare with Low CSAT section (often overlapping)
- Focus on conversations where both metrics are poor
- Use for agent coaching opportunities
- Identify systemic vs. individual performance issues

### Summary Statistics

Two side-by-side tables providing statistical overview:

**Score Averages (Left)**:
- Mean value for each metric across all conversations
- Benchmark for "typical" performance
- Target for improvement initiatives

**Score Standard Deviations (Right)**:
- Measure of score variability
- High values indicate inconsistent service quality
- Low values indicate predictable, standardized service

**Interpretation**:
- **High average + Low deviation**: Consistently good service
- **High average + High deviation**: Unpredictable quality
- **Low average + High deviation**: Some terrible, some good
- **Low average + Low deviation**: Consistently poor service

---

## Workflow Recommendations

### Initial Analysis Workflow

1. **Upload data** via sidebar
2. **Run analysis** and wait for completion
3. **Check Overview** for overall health metrics
4. **Review Distributions** for patterns
5. **Investigate Insights** for problem conversations
6. **Examine Details** for specific problematic conversations

### Problem Investigation Workflow

1. Go to **Insights tab**
2. Identify conversation with low CSAT or high improvement needed
3. Click on **Conversation Details tab**
4. Select the problematic conversation
5. Review radar chart for specific weak areas
6. Read conversation messages to understand context
7. Document findings for training or process changes

### Quality Monitoring Workflow

1. Run analysis on new conversation batches regularly
2. Compare **Overview metrics** over time
3. Monitor **Distribution** changes (are patterns shifting?)
4. Track **Insights** counts (improving or worsening?)
5. Export results for trend analysis

---

## Understanding the Metrics

### CustomerSentiment (1-5)
- **What it measures**: Customer's emotional state at conversation END
- **Low score means**: Customer left frustrated/angry
- **High score means**: Customer left satisfied/happy
- **Focus on**: Final impression, not average throughout

### AgentSentiment (1-5)
- **What it measures**: Agent professionalism and helpfulness
- **Low score means**: Unprofessional, unhelpful behavior
- **High score means**: Exceptional service quality
- **Focus on**: Tone, responsiveness, solution quality

### ClosureSentiment (1-5)
- **What it measures**: Issue resolution quality
- **Low score means**: Problem unresolved or poor ending
- **High score means**: Issue fully resolved with confirmation
- **Focus on**: Outcome, not process

### ImprovementNeeded (1-5)
- **What it measures**: How much the service needs enhancement
- **Low score means**: Excellent interaction (1 = minimal improvement)
- **High score means**: Poor interaction (5 = major improvement urgent)
- **Note**: INVERSE scale - lower is better

### CSAT (1-5)
- **What it measures**: Predicted overall customer satisfaction
- **Low score means**: Customer very dissatisfied, may complain
- **High score means**: Customer very satisfied, may recommend
- **Focus on**: Holistic assessment combining all factors

---

## Tips and Best Practices

### Data Upload
- Ensure CSV has required columns: conv_id, turn_index, role, text
- Keep conversations focused (avoid mixing multiple issues in one conv_id)
- Use consistent conv_id format for tracking

### Analysis Execution
- Process 50-100 conversations at a time for optimal performance
- Use "Retry Failed Analyses" if some conversations fail
- Monitor progress bar for completion status

### Interpreting Results
- Don't fixate on single conversations; look for patterns
- Compare distributions over time to track improvement
- Use radar charts to identify conversation "profiles"
- Cross-reference low CSAT with high improvement needed

### Taking Action
- Export data for further analysis in Excel/Python
- Share specific conversation IDs with team members
- Use insights to prioritize training topics
- Re-analyze after implementing changes to measure impact

### Performance Optimization
- Larger files may take several minutes to process
- Each conversation requires an API call (~2-4 seconds)
- Consider batching very large datasets
- Results persist in session; download before closing browser

---

## Troubleshooting

### No data showing in tabs
**Issue**: Tabs are empty after upload
**Solution**: Click "Run Analysis" button in sidebar

### Analysis takes too long
**Issue**: Progress bar stuck or very slow
**Solution**: Check internet connection, verify API key, reduce batch size

### Red cells everywhere in Overview
**Issue**: Most scores are low (≤2)
**Solution**: Review sample conversations to ensure data quality; may indicate systemic issues

### Correlations seem wrong
**Issue**: Expected relationships not showing in correlation matrix
**Solution**: Ensure enough data variety (at least 20+ conversations); check for data quality issues

### Can't see conversation messages in Details
**Issue**: Messages section not showing
**Solution**: Raw data only displays if original CSV is uploaded; re-upload if needed

---

## Advanced Usage

### Exporting Results

Results can be copied from tables or downloaded:
1. Hover over any table
2. Click the expand icon (top-right corner)
3. Use "Download as CSV" option
4. Open in Excel/Google Sheets for further analysis

### Comparing Datasets

To compare different time periods or teams:
1. Analyze first dataset, note key metrics
2. Export results to CSV
3. Clear session (refresh page)
4. Upload and analyze second dataset
5. Compare exported CSVs manually

### Custom Filtering

Use Overview table features:
1. Click column headers to sort
2. Look for patterns in sorted data
3. Identify conversation ID ranges with issues
4. Focus on specific score ranges

---

## Keyboard Shortcuts

- **Ctrl/Cmd + R**: Refresh page (clears analysis)
- **Tab**: Navigate between UI elements
- **Arrow keys**: Navigate in dropdown menus
- **Esc**: Close expanded table view

---

## Getting Help

If you encounter issues:

1. Check console logs (F12 in browser) for error messages
2. Verify API key is valid and has credits
3. Ensure CSV format matches requirements
4. Review README.md for detailed troubleshooting
5. Check validation_results.csv for prompt accuracy issues

---

## Next Steps

After mastering the dashboard:

1. **Regular monitoring**: Schedule weekly/monthly analysis runs
2. **Trend tracking**: Keep historical data for comparison
3. **Training programs**: Use insights to guide agent development
4. **Process improvement**: Address systemic issues identified
5. **Custom analysis**: Export data for specialized reporting needs

---

**Version**: 1.0.0
**Last Updated**: November 30, 2025
**For technical details**: See README.md and technical documentation
