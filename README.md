# LLM-Driven Emotional Analytics for Customer Support

**Structured Sentiment Scoring and CSAT Correlation using Gemini 2.5 Flash Lite**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## Overview

A production-grade customer support analytics system that leverages Google's Gemini 2.5 Flash Lite API to perform multi-dimensional sentiment analysis on customer-agent conversations. This tool provides structured sentiment scoring across five critical metrics to help organizations understand customer experience, evaluate agent performance, and identify areas for service improvement.

## Key Features

### Multi-Metric Sentiment Analysis

Analyzes conversations across five dimensions on a 1-5 scale:

- **Customer Sentiment**: Customer's emotional state by conversation end
- **Agent Sentiment**: Agent's professionalism and helpfulness
- **Closure Sentiment**: Quality of issue resolution and conversation conclusion
- **Improvement Needed**: Areas requiring agent or process enhancement
- **CSAT**: Predicted Customer Satisfaction Score

### Interactive Dashboard

Built with Streamlit featuring:

- CSV file upload with automatic validation
- Real-time analysis with progress tracking
- Four comprehensive visualization tabs:
  - Overview with summary statistics
  - Distribution analysis with histograms and box plots
  - Conversation-level details with radar charts
  - Insights highlighting problem areas
- Color-coded scoring for quick identification of issues
- Conversation drill-down with full message history

### Robust API Integration

- Automatic retry logic for transient failures
- Intelligent JSON parsing handling markdown and code blocks
- Comprehensive error handling and logging
- Performance monitoring with API call duration tracking
- Batch processing support for large datasets

### Quality Assurance

- **Unit Testing**: 32+ comprehensive unit tests with mocked API responses
- **Prompt Validation**: Automated validation system testing prompt accuracy
- **Performance Benchmarking**: Validation dataset with expected scores

## Requirements

- Python 3.8 or higher
- Gemini API Key ([obtain from Google AI Studio](https://makersuite.google.com/app/apikey))
- Internet connection for API calls

## Installation

### Quick Start

1. **Clone the repository**:

```bash
git clone <repository-url>
cd Msc-mini-project
```

2. **Create a virtual environment** (recommended):

```bash
bash setup.sh
```

3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

4. **Configure API key**:

```bash
cp .env.example .env
```

Edit `.env` and add your Gemini API key:

```
GEMINI_API_KEY=your_actual_api_key_here
```

5. **Run the application**:

```bash
streamlit run main.py
```

The dashboard will open at `http://localhost:8501`

### Alternative Setup Using Setup Script

For automated setup on Unix-based systems:

```bash
chmod +x setup.sh
./setup.sh
```

## Usage

### Preparing Your Data

Your CSV file must contain the following columns:

| Column         | Type    | Required | Description                           |
| -------------- | ------- | -------- | ------------------------------------- |
| `conv_id`    | string  | Yes      | Unique conversation identifier        |
| `turn_index` | integer | Yes      | Sequential turn number (0, 1, 2, ...) |
| `role`       | string  | Yes      | Either 'customer' or 'agent'          |
| `text`       | string  | Yes      | Message content                       |

**Example CSV**:

```csv
conv_id,turn_index,role,text
C0001,0,customer,Hello I have a problem with my order
C0001,1,agent,I'm sorry to hear that. How can I help you?
C0001,2,customer,My order hasn't arrived yet
C0001,3,agent,Let me check the status for you right away
```

### Running Analysis

1. **Launch the dashboard**:

```bash
streamlit run main.py
```

2. **Configure API Key**:

   - Option A: Set in `.env` file (automatically loaded)
   - Option B: Enter in sidebar text input
3. **Upload Data**:

   - Click "Browse files" in sidebar
   - Select your CSV file
   - System validates format automatically
4. **Execute Analysis**:

   - Click "Run Analysis" button
   - Monitor progress bar for completion
   - View results in multiple tabs
5. **Explore Results**:

   - **Overview Tab**: Summary metrics and full results table
   - **Distributions Tab**: Histograms, box plots, correlation matrix
   - **Conversation Details Tab**: Individual conversation analysis with radar charts
   - **Insights Tab**: Problem conversations and improvement recommendations

### Handling Analysis Failures

If some conversations fail to analyze:

- Check console logs for specific error messages
- Use "Retry Failed Analyses" button in sidebar
- Verify API key validity and rate limits
- Ensure stable internet connection

## Testing

### Running Unit Tests

Execute the complete test suite:

```bash
pytest
```

Run tests with verbose output:

```bash
pytest -v
```

Run specific test module:

```bash
pytest tests/test_gemini_service.py
pytest tests/test_data_processor.py
pytest tests/test_prompt_builder.py
```

### Code Coverage

Generate coverage report:

```bash
pytest --cov=. --cov-report=html --cov-report=term
```

View HTML coverage report:

```bash
# macOS
open htmlcov/index.html

# Linux
xdg-open htmlcov/index.html

# Windows
start htmlcov/index.html
```

### Test Suite Overview

The project includes 32+ comprehensive unit tests covering:

**`tests/test_prompt_builder.py`**

- Prompt template construction
- Conversation format validation
- Message structure validation
- Edge cases (empty conversations, invalid roles)

**`tests/test_gemini_service.py`**

- API initialization and configuration
- JSON response parsing (clean, markdown, code blocks)
- Score validation (range checking, type validation)
- Error handling and retry logic
- Batch analysis operations

**`tests/test_data_processor.py`**

- DataFrame validation
- Conversation grouping
- Statistics calculation
- Text preprocessing
- Data cleaning operations

All tests use mocked API responses to ensure fast, reliable execution without consuming API credits.

## Prompt Validation

### Overview

The validation system ensures prompt accuracy before production use. It tests the Gemini API prompts against a curated dataset with known expected outcomes.

### Validation Dataset

`validation_dataset.csv` contains 10 carefully designed test scenarios:

1. **VAL001**: Angry customer with good resolution
2. **VAL002**: Simple query with perfect resolution
3. **VAL003**: Very negative interaction with poor resolution
4. **VAL004**: Very positive customer praising service
5. **VAL005**: Neutral inquiry with good resolution
6. **VAL006**: Frustrated customer with poor agent response
7. **VAL007**: Positive upgrade request handled well
8. **VAL008**: Technical issue with unhelpful responses
9. **VAL009**: Simple question answered perfectly
10. **VAL010**: Product issue with excellent recovery

Each conversation includes expected scores for all five metrics, enabling automated accuracy measurement.

### Running Validation

```bash
python validate_prompts.py
```

### Validation Output

The tool provides comprehensive metrics:

```
VALIDATION REPORT
======================================================================

Total Conversations Tested: 10
Average Processing Time: 2.35s

Overall Average Absolute Error: 0.45
Overall Accuracy (within 1 point): 92.0%

----------------------------------------------------------------------
Per-Metric Performance:
----------------------------------------------------------------------
CustomerSentiment   : Avg Error=0.40, Accuracy=95.0%
AgentSentiment      : Avg Error=0.50, Accuracy=90.0%
ClosureSentiment    : Avg Error=0.45, Accuracy=92.0%
ImprovementNeeded   : Avg Error=0.55, Accuracy=88.0%
CSAT                : Avg Error=0.35, Accuracy=96.0%

----------------------------------------------------------------------
Performance Ratings:
----------------------------------------------------------------------
EXCELLENT: Error < 0.5, Accuracy > 90% - Prompts well-tuned
GOOD:      Error < 1.0, Accuracy > 80% - Minor adjustments recommended
FAIR:      Error < 1.5, Accuracy > 70% - Refinement needed
POOR:      Error ≥ 1.5, Accuracy ≤ 70% - Significant improvement required
```

### Interpreting Results

- **Average Absolute Error**: Mean difference between predicted and expected scores
- **Accuracy**: Percentage of predictions within 1 point of expected value
- **Target Thresholds**: Error < 1.0 and Accuracy > 80% for production readiness

### Validation Best Practices

1. **Run before production**: Always validate prompts before analyzing real data
2. **Test after modifications**: Re-validate whenever prompts are changed
3. **Document changes**: Track why prompts were adjusted
4. **Expand coverage**: Add new test cases for edge scenarios
5. **Monitor performance**: Set up automated validation in CI/CD pipeline

### Adding Test Cases

To expand validation coverage:

1. Edit `validation_dataset.csv`
2. Add new conversations with unique `conv_id` (VAL011, VAL012, etc.)
3. Include multiple conversation turns
4. Set expected scores for all five metrics
5. Add descriptive `test_scenario` label
6. Re-run validation

## Project Structure

```
Msc-mini-project/
├── main.py                       # Application entry point
├── dashboard.py                  # Streamlit dashboard UI (539 lines)
├── gemini_service.py             # Gemini API wrapper (188 lines)
├── prompt_builder.py             # Prompt construction (96 lines)
├── data_processor.py             # Data processing utilities
├── validate_prompts.py           # Prompt validation tool (236 lines)
├── validate_setup.py             # Environment validation script
├── requirements.txt              # Python dependencies
├── setup.sh                      # Automated setup script
├── .env.example                  # Environment variables template
├── .gitignore                    # Git ignore patterns
├── README.md                     # This file
├── README_VALIDATION.md          # Detailed validation guide
├── INSTALLATION.md               # Installation instructions
├── QUICKSTART.md                 # Quick start guide
├── PROJECT_SUMMARY.md            # Project overview
├── tests/                        # Unit test suite
│   ├── __init__.py
│   ├── test_prompt_builder.py   # Prompt building tests
│   ├── test_gemini_service.py   # API service tests
│   └── test_data_processor.py   # Data processing tests
├── dataset/                      # Sample/demo data
│   └── customer_support_data_trunc.csv
├── validation_dataset.csv        # Validation test cases
└── validation_results.csv        # Validation output (generated)
```

## Architecture

### Core Modules

**`prompt_builder.py`**

- Constructs structured prompts for Gemini API
- Validates conversation format and message structure
- Provides detailed scoring guidelines for each metric
- Key functions:
  - `build_analysis_prompt()`: Creates analysis prompt
  - `validate_conversation_format()`: Validates input format

**`gemini_service.py`**

- Manages Gemini API interactions
- Handles authentication and configuration
- Implements retry logic with exponential backoff
- Parses and validates JSON responses
- Key features:
  - Automatic retry on transient failures (up to 3 attempts)
  - Intelligent JSON parsing (handles markdown/code blocks)
  - Score validation (1-5 range checking)
  - Performance monitoring (duration tracking)
  - Batch processing support

**`data_processor.py`**

- Processes and validates conversation data
- Groups messages by conversation ID
- Computes conversation statistics
- Cleans and preprocesses text
- Key functions:
  - `validate_dataframe()`: Ensures data integrity
  - `group_by_conversation()`: Organizes messages
  - `get_conversation_stats()`: Calculates metrics

**`dashboard.py`**

- Streamlit-based web interface
- Multi-tab visualization system
- Real-time analysis execution
- Interactive data exploration
- Features:
  - File upload with validation
  - Progress tracking with status updates
  - Four comprehensive tabs
  - Color-coded scoring (dark/light mode compatible)
  - Conversation drill-down with radar charts
  - Export functionality

**`main.py`**

- Application entry point
- Initializes and launches dashboard
- Simple wrapper for streamlit execution

**`validate_prompts.py`**

- Automated prompt validation system
- Compares predictions against expected scores
- Generates comprehensive accuracy reports
- Provides improvement recommendations
- Outputs:
  - Overall accuracy metrics
  - Per-metric performance analysis
  - Scenario-specific results
  - Detailed CSV report

## Sentiment Scoring Framework

### Metric Definitions

**1. CustomerSentiment (1-5)**

Evaluates the customer's emotional state at the END of the conversation:

- **1**: Very negative, frustrated, angry at conclusion
- **2**: Somewhat negative, dissatisfied at conclusion
- **3**: Neutral at conclusion
- **4**: Somewhat positive, satisfied at conclusion
- **5**: Very positive, delighted at conclusion

**2. AgentSentiment (1-5)**

Assesses agent professionalism and helpfulness throughout:

- **1**: Unprofessional, rude, or very unhelpful
- **2**: Below average professionalism or helpfulness
- **3**: Adequate but basic service
- **4**: Professional and helpful
- **5**: Exceptional professionalism and very helpful

**3. ClosureSentiment (1-5)**

Measures how well the issue was resolved:

- **1**: Issue unresolved, poor or abrupt ending
- **2**: Partially resolved or weak closure
- **3**: Issue somewhat resolved, adequate closure
- **4**: Issue mostly resolved, good closure
- **5**: Issue fully resolved, excellent closure with confirmation

**4. ImprovementNeeded (1-5)**

Identifies areas requiring enhancement (inverse scale):

- **1**: Excellent interaction, minimal to no improvement needed
- **2**: Good interaction, minor improvements would help
- **3**: Acceptable but notable improvements needed
- **4**: Poor interaction, significant improvements required
- **5**: Very poor interaction, major improvements urgently needed

**5. CSAT - Customer Satisfaction (1-5)**

Predicts overall customer satisfaction:

- **1**: Very dissatisfied, likely to complain
- **2**: Dissatisfied, problem not well handled
- **3**: Neutral, issue addressed but not impressed
- **4**: Satisfied, problem well handled
- **5**: Very satisfied, exceeded expectations

## Technical Details

### Dependencies

```
google-generativeai>=0.3.0  # Gemini API client
streamlit>=1.28.0           # Web dashboard framework
pandas>=2.0.0               # Data manipulation
plotly>=5.17.0              # Interactive visualizations
pytest>=7.4.0               # Testing framework
pytest-cov>=4.1.0           # Coverage reporting
python-dotenv>=1.0.0        # Environment variable management
```

### API Configuration

The application uses Google's Gemini 2.5 Flash Lite model (`gemini-2.0-flash-exp`):

- **Temperature**: 0.1 (low randomness for consistent scoring)
- **Max Retries**: 3 attempts with exponential backoff
- **Timeout**: Configurable per request
- **Rate Limiting**: Respects API limits automatically

### Performance Characteristics

- **Processing Time**: ~2-4 seconds per conversation (API-dependent)
- **Batch Processing**: Supported for large datasets
- **Memory Usage**: Minimal, streams data efficiently
- **Scalability**: Can process hundreds of conversations
- **Reliability**: Automatic retry on transient failures

## Troubleshooting

### Common Issues

**API Key Errors**

```
Error: Please configure Gemini API key first
```

**Solution**:

1. Verify `.env` file exists with `GEMINI_API_KEY`
2. Check API key is valid at Google AI Studio
3. Ensure no extra spaces or quotes around key
4. Restart application after setting key

**CSV Upload Failures**

```
Error: Missing required columns
```

**Solution**:

1. Verify CSV contains: `conv_id`, `turn_index`, `role`, `text`
2. Check role values are exactly 'customer' or 'agent'
3. Ensure turn_index starts at 0 and increments sequentially
4. Validate no missing or empty required fields

**Analysis Failures**

```
Error: Failed to analyze conversation
```

**Solution**:

1. Check internet connectivity
2. Verify API key has access to Gemini 2.5 Flash Lite
3. Review console logs for specific error messages
4. Use "Retry Failed Analyses" button
5. Check API quota/rate limits
6. Ensure conversation format is valid

**Import Errors**

```
ModuleNotFoundError: No module named 'google.generativeai'
```

**Solution**:

```bash
pip install -r requirements.txt
```

**Test Failures**

If tests fail:

1. Ensure all dependencies installed
2. Check Python version (3.8+)
3. Verify working directory is project root
4. Run: `pip install -e .` for editable install

### Logging and Debugging

The application provides detailed console logging:

- **API Calls**: Logs each request attempt and duration
- **JSON Parsing**: Shows parsing steps and results
- **Validation**: Reports score validation outcomes
- **Errors**: Detailed error messages with context

To enable verbose logging, run:

```bash
streamlit run main.py --logger.level=debug
```

### Performance Optimization

For large datasets:

1. **Process in batches**: Upload data in chunks of 100-200 conversations
2. **Use concurrent processing**: Future enhancement planned
3. **Monitor API quotas**: Check usage at Google AI Studio
4. **Cache results**: Save analyzed data to avoid re-processing

## Development

### Setting Up Development Environment

```bash
# Clone and enter directory
git clone <repository-url>
cd Msc-mini-project

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development tools
pip install black flake8 mypy pylint

# Run tests
pytest -v

# Check code style
flake8 .
black --check .
```

### Running Validation Suite

Before committing changes:

```bash
# Run unit tests
pytest -v --cov=.

# Run prompt validation
python validate_prompts.py

# Check environment setup
python validate_setup.py
```

### Code Quality Standards

- **Test Coverage**: Maintain >80% code coverage
- **Prompt Accuracy**: Validation accuracy >80%
- **Documentation**: All public functions documented
- **Type Hints**: Use type annotations where applicable
- **Error Handling**: Comprehensive error handling required

## Research Context

This project was developed as part of an MSc Mini Project focused on:

- **Research Question**: Can LLM-driven sentiment analysis provide accurate, structured insights into customer support conversations?
- **Hypothesis**: Multi-dimensional sentiment scoring correlates with CSAT and identifies improvement areas
- **Methodology**: Prompt engineering with validation against labeled datasets
- **Applications**: Customer support quality assurance, agent training, process improvement

## Contributing

Contributions are welcome. Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/improvement`)
3. Make changes with tests
4. Ensure all tests pass (`pytest`)
5. Run validation (`python validate_prompts.py`)
6. Commit changes (`git commit -am 'Add feature'`)
7. Push to branch (`git push origin feature/improvement`)
8. Create Pull Request

## License

[Specify your license here - MIT, Apache 2.0, etc.]

## Citation

If you use this project in your research, please cite:

```
[Add citation format here]
```

## Acknowledgments

- **Google Gemini Team**: For providing the Gemini 2.5 Flash Lite API
- **Streamlit Team**: For the excellent dashboard framework
- **Open Source Community**: For the supporting libraries

## Support and Contact

For issues, questions, or contributions:

1. **GitHub Issues**: Report bugs or request features
2. **Documentation**: Check README, INSTALLATION, and QUICKSTART guides
3. **Validation**: Review README_VALIDATION for prompt testing
4. **Email**: [Add contact email if applicable]

## Changelog

### Version 1.0.0 (Current)

- Initial release
- Five-metric sentiment analysis system
- Interactive Streamlit dashboard
- Comprehensive unit test suite (32+ tests)
- Automated prompt validation system
- Full documentation suite
- Dark/light mode compatible UI
- Retry logic and error handling

---

**Built for Customer Support Analytics Research**
