```mermaid
flowchart TB
  %% High-Level Architecture: LLM-Driven Emotional Analytics System

  U[User / QA Manager] -->|Upload CSV| UI[Streamlit Dashboard<br/>dashboard.py]
  UI -->|Validate + Preview| DP[Data Processor<br/>data_processor.py]
  DP -->|Grouped Conversations| PB[Prompt Builder<br/>prompt_builder.py]
  PB -->|Structured Prompt| GS[Gemini Service Wrapper<br/>gemini_service.py]
  GS -->|API Call  Gemini 2.5 Flash Lite | LLM[ Gemini 2.5 Flash Lite API ]
  LLM -->|JSON Response| GS
  GS -->|Parsed + Validated Scores| PR[JSON Parser & Validator<br/> inside gemini_service ]
  PR -->|Scores per Conversation| UI
  UI -->|Charts / Tables / Insights| VIZ[Analytics & Visualization<br/> Plotly + Streamlit ]
  UI -->|Export Results| OUT[ CSV / Table Output ]

  %% Cross-cutting concerns
  GS -.-> LOG[Logging + Timing Metrics]
  DP -.-> LOG
  UI -.-> LOG
  PR -.-> ERR[Error Handling + Retry Queue]
  GS -.-> ERR
  UI -->|Retry Failed Rows| ERR

```


```mermaid
flowchart TD
  A[Start] --> B[Upload CSV in Dashboard]
  B --> C{Schema Valid? <br/>Required Columns Present?}
  C -- No --> C1[Show Validation Error<br/>Stop]
  C -- Yes --> D[Clean + Normalize Data<br/>roles, nulls, types]
  D --> E[Group by conversation_id<br/>Sort by turn_id]
  E --> F[For each Conversation]
  F --> G[Build Prompt Text<br/>Prompt Builder]
  G --> H[Call Gemini API<br/>Gemini Service]
  H --> I{Valid JSON Returned?}
  I -- No --> J[Retry with Backoff<br/>up to N attempts]
  J --> I
  I -- Still No --> K[Mark as Failed<br/>Capture Error]
  I -- Yes --> L[Validate Score Range 1..5<br/>and Required Fields]
  L --> M[Store Results per Conversation]
  M --> N{More Conversations?}
  N -- Yes --> F
  N -- No --> O[Compute Summary Metrics<br/>means, distributions, correlations]
  O --> P[Render Dashboard Tabs<br/>Overview/Distributions/Details/Insights]
  P --> Q[Export Results Optional]
  Q --> R[End]

```
