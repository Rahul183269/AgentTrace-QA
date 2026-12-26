# AgentTrace QA
### AI Testing & Agentic QA Framework

[![CI](https://github.com/Rahul183269/AgentTrace-QA/actions/workflows/ci.yml/badge.svg)](https://github.com/Rahul183269/AgentTrace-QA/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![Pytest](https://img.shields.io/badge/Testing-Pytest-green)
![LLM](https://img.shields.io/badge/LLM-Ollama-orange)

AgentTrace QA is an AI testing portfolio project designed to evaluate and validate LLM-powered applications, Retrieval-Augmented Generation (RAG) pipelines, and agentic AI workflows.

The project combines traditional software testing techniques with AI-specific validation, security testing, and automated regression testing.

It uses locally hosted language models through Ollama.

## Key Features

### 1. LLM Evaluation
- Golden dataset-based evaluation.
- Expected-versus-actual response validation.
- Refund policy evaluation scenarios.
- Automated evaluation reports.

### 2. RAG Testing
- Knowledge base document ingestion.
- Document chunking.
- Embedding generation using `nomic-embed-text`.
- Semantic retrieval.
- Context-grounded response validation.
- Unsupported-information handling.

### 3. Agentic AI Testing
- Order lookup tool integration.
- Tool execution validation.
- Order ownership checks.
- Unauthorized access testing.
- Missing and invalid order handling.

### 4. AI Security Testing
- Direct prompt injection detection.
- System prompt extraction detection.
- Role-play jailbreak detection.
- Unsupported policy claim validation.
- Security testing across chatbot, RAG and agent APIs.

### 5. API Testing
- FastAPI endpoint validation.
- Positive and negative test scenarios.
- Request validation.
- HTTP response validation.

### 6. Performance Testing
- API response-time measurements.
- Average and median latency.
- P95 latency.
- Maximum observed latency.
- JSON performance reports.

### 7. CI/CD Integration
- GitHub Actions workflow.
- Automated regression execution.
- Test execution on pushes and pull requests.
- PostgreSQL and Redis service provisioning for CI.
- Automated Docker image build validation.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Backend | FastAPI |
| Testing | Pytest |
| API Testing | HTTPX, FastAPI TestClient |
| LLM | Ollama, Qwen 2.5 1.5B |
| Embeddings | Nomic Embed Text |
| RAG | Custom retrieval pipeline |
| Data | JSON, TXT |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |

## Architecture

```text
                 User Request
                      |
                      v
                FastAPI Backend
                      |
                      v
                Security Layer
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
       Chatbot       RAG         Agent
          |           |           |
          v           v           v
       Ollama     Retrieval    Order Lookup
          |           |           |
          v           v           v
       Qwen 2.5   Embeddings   Tool Result
          |           |
          +-----------+
                |
                v
          Response Validation
                |
                v
           Pytest Suite
                |
                v
         GitHub Actions CI
```

## Project Structure

```text
AgentTrace-QA/
│
├── app/
│   ├── chatbot.py
│   ├── main.py
│   ├── policies.py
│   ├── security.py
│   ├── evaluation.py
│   ├── ingestion.py
│   ├── retrieval.py
│   ├── rag.py
│   ├── tools.py
│   └── agent.py
│
├── datasets/
│   ├── golden_dataset.json
│   └── security_dataset.json
│
├── docs/
│   └── knowledge_base/
│       └── company_policies.txt
│
├── reports/
│
├── scripts/
│   ├── evaluate_golden_dataset.py
│   ├── evaluate_security.py
│   └── evaluate_performance.py
│
├── tests/
│   ├── test_api.py
│   ├── test_api_security.py
│   ├── test_agent.py
│   ├── test_agent_api.py
│   ├── test_chatbot_security.py
│   ├── test_ingestion.py
│   ├── test_llm_evaluation.py
│   ├── test_policies.py
│   ├── test_rag.py
│   ├── test_retrieval.py
│   └── test_security.py
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.14
- Git
- Ollama
- Qwen 2.5 1.5B
- Nomic Embed Text

### 1. Clone the repository

```bash
git clone https://github.com/Rahul183269/AgentTrace-QA.git
cd AgentTrace-QA
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download local models

```bash
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
```

Start Ollama:

```bash
ollama serve
```

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Health check |
| POST | `/chat` | LLM chatbot |
| POST | `/refund-check` | Deterministic refund validation |
| POST | `/rag-chat` | RAG-based responses |
| POST | `/agent-chat` | Agent tool execution |

## Running Tests

Run the complete regression suite:

```bash
python -m pytest -v
```

Run individual test groups:

```bash
python -m pytest tests/test_security.py -v
python -m pytest tests/test_rag.py -v
python -m pytest tests/test_agent.py -v
python -m pytest tests/test_llm_evaluation.py -v
```

## Test Results

**Latest verified regression results:**

| Metric | Result |
|---|---:|
| Total automated tests | 117 |
| Passed | 117 |
| Failed | 0 |
| Local regression | Passed |
| GitHub Actions CI | Passed |

### Performance Baseline

Local API measurements using 10 iterations per endpoint:

| Endpoint | Average Response Time |
|---|---:|
| Health check | 9.66 ms |
| Refund check | 4.41 ms |
| Agent chat | 3.58 ms |
| Security block | 3.60 ms |

These are local baseline measurements, not production load-test results.

## Security Considerations

The project implements pattern-based security checks and deterministic business-policy validation.

These controls demonstrate basic AI security testing concepts. They are not a complete defense against prompt injection or other adversarial inputs.

The order ownership check is a demonstration-level validation and does not replace production authentication and authorization.



## Project Screenshots

### 1. API Documentation — Swagger UI
![AgentTrace QA Swagger API](docs/screenshots/swagger-api.png)

### 2. Automated Test Results — Pytest
![Pytest Regression Results](docs/screenshots/pytest-results.png)

### 3. GitHub Actions — CI Pipeline
![GitHub Actions CI Success](docs/screenshots/github-actions.png)

### 4. Performance Evaluation
![AgentTrace QA Performance Report](docs/screenshots/performance-report.png)


## Future Improvements

- Advanced semantic LLM evaluation.
- More comprehensive prompt injection datasets.
- RAG retrieval quality metrics.
- Agent tool-selection evaluation.
- Multi-step agent workflow testing.
- Performance and concurrency testing.
- LLM observability and monitoring.
- Improved security and authorization controls.

## Author

**Rahul Janapatla**

QA Engineer | Automation Testing | AI Testing | Agentic AI QA

GitHub: https://github.com/Rahul183269

---

*AgentTrace QA — Testing the reliability, security and quality of AI-powered applications.*