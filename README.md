# PaperMate AI

**An AI-Powered Academic Research Assistant**

PaperMate AI is an LLM-powered research assistant designed to help students discover, understand, and compare academic research papers.

It uses an AI Agent equipped with three specialized tools to support academic research workflows through a conversational interface.

## Features

### 1. Academic Paper Search
- Search academic papers using research topics and keywords.
- Retrieve academic metadata from the OpenAlex API.
- Display paper titles, authors, publication years, abstracts, DOIs, and available PDF links.
- Handle spelling variations and search errors.
- Prioritize papers with available abstracts.

### 2. Research Paper Summarization
- Extract text from accessible PDF files.
- Automatically fall back to the paper abstract when full-text extraction is unavailable.
- Generate structured summaries containing:
  - Research Problem
  - Methodology
  - Dataset
  - Results
  - Limitations
- Identify missing information instead of inventing research findings.

### 3. Research Paper Comparison
- Compare two or three research papers.
- Analyze their research problems, methodologies, models, datasets, and results.
- Identify similarities, differences, and research limitations.
- Generate structured comparative analysis.

### 4. Conversational AI Agent
- Maintain conversation history.
- Decide which tools are needed to fulfill user requests.
- Execute multiple tool calls when necessary.
- Use tool results to generate responses.
- Support multi-step research workflows.

### 5. Web-Based Chat Interface
- Interactive chat interface built with Streamlit.
- Conversational interaction with PaperMate.
- Session-based conversation history.
- Simple and user-friendly interface.

## System Architecture

PaperMate follows a tool-using LLM Agent architecture.

```mermaid
flowchart TD
    A([User]) --> B[Streamlit UI / CLI]
    B --> C[PaperMate Agent]
    C --> D[LLM]
    D --> E{Agent Loop}
    E --> F[Tool Dispatcher]

    F --> G[Search Papers]
    F --> H[Summarize Paper]
    F --> I[Compare Papers]

    G --> J[(OpenAlex API)]
    H --> K[PDF / Abstract Extraction]
    I --> D

    J --> L[Tool Results]
    K --> L
    L --> E

    E --> M[Final Response]
    M --> B
```

### Agent Tools

| Tool | Description |
|---|---|
| `search_papers` | Finds academic papers using OpenAlex. |
| `summarize_paper` | Generates structured summaries of research papers. |
| `compare_papers` | Compares two or three summarized research papers. |

## Project Structure

```text
papermate-ai/
│
├── src/
│   ├── agent.py
│   ├── dispatcher.py
│   ├── prompts.py
│   ├── schemas.py
│   ├── tools.py
│   └── main.py
│
├── tests/
│   ├── test_cases.json
│   ├── test_quota_handling.py
│   ├── eval_search.py
│   └── verified_eval_results.json
│
├── ui/
│   └── app.py
│
├── .streamlit/
│   └── config.toml
│
├── data/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Technologies

- **Python** – Core programming language.
- **OpenAI Python SDK** – Communication with an OpenAI-compatible LLM service.
- **OpenAlex API** – Academic paper discovery and metadata retrieval.
- **PyMuPDF** – PDF text extraction.
- **python-dotenv** – Environment variable management.
- **Streamlit** – Web-based chat interface.
- **Pytest** – Automated testing.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/mohammadnaderkhani/papermate-ai.git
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

**Linux / macOS:**

```bash
source papermate/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root directory.

You can use `.env.example` as a template.

Configure the following variables:

```env
LLM_BASE_URL=your_llm_base_url
LLM_API_KEY=your_llm_api_key
LLM_MODEL=your_model_name
OPENALEX_API_KEY=your_openalex_api_key
```

**Notes:**
- The LLM configuration is required to run PaperMate.
- The OpenAlex API key is optional.
- OpenAlex can also be accessed without an API key, subject to its usage limits.
- Never commit your `.env` file or expose API keys publicly.

## Running PaperMate

### Web Interface

Start the Streamlit application:

```bash
streamlit run ui/app.py
```

Open the local URL displayed in the terminal.

### Terminal Interface

Run the command-line application:

```bash
python -m src.main
```

You can then interact with PaperMate directly through the terminal.

### Example Requests

```text
Find 5 academic papers about federated learning.

Summarize the first paper.

Compare the first two papers.

Find papers about computer vision.
```

Type `exit` or `quit` to end the terminal session.

## Evaluation

PaperMate includes a structured evaluation suite with **20 test scenarios** across four categories:

1. Academic paper search
2. Research paper summarization
3. Research paper comparison
4. Agent behavior and conversation management

Each test case defines expected behavior and evaluation criteria.

The evaluation system supports the following statuses:

| Status | Description |
|---|---|
| PASS | The test satisfies its evaluation criteria. |
| FAIL | The test does not satisfy its evaluation criteria. |
| BLOCKED | Execution is prevented by an external limitation, such as an API quota. |
| NEEDS_MANUAL_REVIEW | Human verification is required. |

### Run the Evaluation Suite

```bash
python -m tests.eval_search
```

### Run Individual Tests

```bash
python -m pytest tests/test_quota_handling.py -v
```

Evaluation results are saved in:

```text
tests/verified_eval_results.json
```

Some research relevance and response-quality criteria require manual review because they cannot be reliably determined through simple automated checks.

## Current Development Status

| Component | Status |
|---|---|
| OpenAlex integration | Implemented |
| Academic paper search | Implemented |
| Paper summarization | Implemented |
| Paper comparison | Implemented |
| LLM tool calling | Implemented |
| Agent Loop | Implemented |
| Conversation history | Implemented |
| API error and quota handling | Implemented |
| Streamlit web interface | Implemented |
| Terminal interface | Implemented |
| 20-scenario evaluation suite | Implemented |

## Limitations

- Search relevance depends on the metadata and abstracts available through OpenAlex.
- Full-text summarization depends on PDF accessibility and extraction quality.
- Abstract-based summaries may not contain all methodological or experimental details.
- LLM-generated summaries and comparisons should be verified against the original research papers.
- External API availability and rate limits may affect search operations.

## Data Source

PaperMate uses [OpenAlex](https://openalex.org/) as its academic metadata source.

## Future Improvements

- Improve academic search relevance.
- Expand automated evaluation coverage.
- Improve PDF extraction reliability.
- Add source traceability and citation support.
- Enhance the user interface and research workflow.

## Project Goal

PaperMate AI explores how LLM-based agents and external tools can support academic research workflows.

The project was developed as part of an AI learning and portfolio-building journey.