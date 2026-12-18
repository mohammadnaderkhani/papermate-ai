# PaperMate AI

**Your AI-Powered Academic Research Assistant**

PaperMate AI is an LLM-powered research assistant designed to help students find, understand, and compare academic research papers.

The project uses an AI Agent equipped with three tools to support common academic research tasks.

## Features

### 1. Search Academic Papers
- Search for academic papers using keywords and research topics.
- Retrieve paper metadata from OpenAlex.
- Display titles, authors, publication years, abstracts, DOIs, and available PDF links.

### 2. Summarize Research Papers
- Extract text from accessible PDF files.
- Use abstracts when full-text extraction is unavailable.
- Generate structured summaries containing:
  - Research Problem
  - Methodology
  - Dataset
  - Results
  - Limitations

### 3. Compare Research Papers
- Compare two or three research papers.
- Analyze their research problems, methodologies, models, datasets, and results.
- Identify similarities, differences, and limitations.

### 4. Conversational AI Agent
- Maintain conversation history.
- Decide when to call available tools.
- Execute multiple tool calls when necessary.
- Return responses based on tool results.

## Architecture

PaperMate follows a simple tool-based AI Agent architecture.

## System Architecture

```mermaid
flowchart TD
    A([User]) --> B[PaperMate Agent]
    B --> C[LLM]
    C --> D{Agent Loop}
    D --> E[Dispatcher]

    E --> F[Search Papers]
    E --> G[Summarize Paper]
    E --> H[Compare Papers]

    F --> I[(OpenAlex API)]
    G --> J[PDF / Abstract]
    H --> K[LLM]

    I --> L[Tool Results]
    J --> L
    K --> L

    L --> D
    D --> M[LLM Response]
    M --> N([User])

    classDef user fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef core fill:#e0e7ff,stroke:#4f46e5,color:#312e81
    classDef tool fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef data fill:#fef3c7,stroke:#d97706,color:#78350f

    class A,N user
    class B,C,D,E,M core
    class F,G,H tool
    class I,J,K,L data
```

## Project Structure

```text
papermate-ai/
│
├── src/
│   ├── tools.py
│   ├── prompts.py
│   ├── schemas.py
│   ├── dispatcher.py
│   ├── agent.py
│   ├── main.py
│   └── test_tool_call.py
│
├── tests/
│   └── eval_search.py
│
├── data/
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

### Main Components

| File | Responsibility |
|---|---|
| `tools.py` | Implements the three research tools and supporting functions. |
| `prompts.py` | Contains system and task-specific prompts. |
| `schemas.py` | Defines tool-calling schemas. |
| `dispatcher.py` | Maps tool names to executable functions. |
| `agent.py` | Implements the Agent Loop and conversation history. |
| `main.py` | Provides the terminal-based interface. |
| `test_tool_call.py` | Tests LLM tool-calling functionality. |
| `tests/eval_search.py` | Runs initial search evaluation scenarios. |

## Technologies

- Python 3.11
- OpenAI Python SDK
- OpenAI-compatible LLM API
- OpenAlex API
- PyMuPDF
- python-dotenv

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd papermate-ai
```

### 2. Create a virtual environment

```bash
python -m venv papermate
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.\papermate\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root directory.

Add the following variables:

```env
LLM_BASE_URL=your_llm_base_url
LLM_API_KEY=your_llm_api_key
LLM_MODEL=your_model_name
OPENALEX_API_KEY=your_openalex_api_key
```

The OpenAlex API key is optional. The API can also be used without one, subject to its applicable usage limits.

**Important:** Never commit your `.env` file or expose API keys publicly.

## Running PaperMate

Activate the virtual environment and run:

```bash
python -m src.main
```

You can then interact with PaperMate through the terminal.

Example requests:

```text
Find 5 papers about Federated Learning.

Summarize the first paper.

Compare the first two papers.

Find papers about Computer Vision.
```

Type `exit` or `quit` to end the conversation.

## Evaluation

PaperMate is being evaluated through a structured evaluation process.

The evaluation plan includes 20 test cases across four categories:

1. Academic paper search
2. Paper summarization
3. Paper comparison
4. Agent behavior and conversation management

Each test case includes:

- User input
- Expected behavior
- Acceptance criteria
- Initial execution results
- Evaluation decision
- Re-evaluation results after improvements

The initial search evaluation currently includes three scenarios:

- Exact topic search
- Search with spelling errors
- Search for a different research topic

Run the initial search evaluation using:

```bash
python -m tests.eval_search
```

Results are saved in:

```text
tests/eval_results.json
```

The evaluation process is ongoing. The initial results will be used as a baseline for measuring future improvements.

## Current Development Status

| Component | Status |
|---|---|
| OpenAlex integration | Implemented |
| Paper search tool | Implemented |
| Paper summarization tool | Implemented |
| Paper comparison tool | Implemented |
| Tool-calling schemas | Implemented |
| Dispatcher | Implemented |
| Agent Loop | Implemented |
| Conversation history | Implemented |
| Terminal interface | Implemented |
| Initial search evaluation | Started |
| Full 20-test evaluation | In progress |
| Agent improvements and re-evaluation | Pending |
| Graphical user interface | Planned |

## Future Improvements

- Improve search relevance and typo handling.
- Expand automated evaluation coverage.
- Improve error handling and response reliability.
- Build a graphical chat interface.
- Improve academic source traceability.

## Data Source

PaperMate uses [OpenAlex](https://openalex.org/) to retrieve academic research metadata.

## Project Goal

The goal of PaperMate is to explore how LLM-based agents can use external tools to support academic research workflows.

This project is being developed as part of an AI learning and portfolio-building journey.
