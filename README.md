# AgentTrace QA
### AI Testing & Agentic QA Framework

[![CI](https://github.com/Rahul183269/AgentTrace-QA/actions/workflows/ci.yml/badge.svg)](https://github.com/Rahul183269/AgentTrace-QA/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![Pytest](https://img.shields.io/badge/Testing-117%20passing-green)
![LLM](https://img.shields.io/badge/LLM-Ollama-orange)
![Database](https://img.shields.io/badge/Database-PostgreSQL-blue)
![Cache](https://img.shields.io/badge/Cache-Redis-red)
![Docker](https://img.shields.io/badge/Container-Docker-2496ED)

**AgentTrace QA** is an AI testing and agentic QA portfolio project built to evaluate the reliability, correctness, security and behavior of LLM-powered applications.

The project combines traditional API and software testing with AI-specific evaluation, Retrieval-Augmented Generation (RAG), agentic tool execution, security validation, authentication, database operations, caching and reliability mechanisms.

It uses locally hosted language models through Ollama, with FastAPI providing the application API.

---

## 1. Project Objectives

The project demonstrates how to test and validate an AI-powered customer-support application across multiple quality dimensions:

- Validate LLM-generated responses against expected results.
- Evaluate RAG retrieval and context-grounded responses.
- Test agentic workflows and tool execution.
- Validate authentication and customer-level authorization.
- Detect potentially unsafe or adversarial inputs.
- Validate structured LLM responses.
- Test streaming and asynchronous API workflows.
- Exercise database operations and caching.
- Evaluate API reliability and response performance.
- Automate regression testing through CI/CD.

## 2. Complete System Architecture

The following diagram represents the implemented backend and testing infrastructure.

```mermaid
flowchart TB
    U[Client / API Consumer]

    subgraph API["FastAPI Application"]
        R[API Routes]
        SEC[Input Security Validation]
        AUTH[JWT Authentication]
        CHAT[Chat Service]
        RAG[RAG Service]
        AGENT[Agent Service]
        STRUCT[Structured Response]
        STREAM[Streaming Response]
        REFUND[Refund Policy Validation]
        ASYNC[Async Order API]
    end

    subgraph AI["Local AI Layer"]
        LLM[LLM Provider Interface]
        OLLAMA[Ollama]
        QWEN[Qwen 2.5 1.5B]
        EMB[Nomic Embed Text]
    end

    subgraph KNOWLEDGE["RAG Knowledge Pipeline"]
        DOC[Policy Documents]
        ING[Document Ingestion and Chunking]
        RET[Embedding and Semantic Retrieval]
    end

    subgraph DATA["Data and Infrastructure"]
        PG[(PostgreSQL)]
        REDIS[(Redis)]
        REPO[Repository Layer]
        CACHE[Redis Cache Layer]
        MODELS[Customer and Order Models]
    end

    subgraph QUALITY["Quality Engineering"]
        PYTEST[Pytest Regression Suite]
        EVAL[Golden Dataset Evaluation]
        SECURITY[Security Evaluation]
        PERF[Performance Evaluation]
        REPORT[JSON Reports]
        CI[GitHub Actions CI]
        DOCKER[Docker Image Build]
    end

    U --> R
    R --> AUTH
    R --> SEC

    R --> CHAT
    R --> RAG
    R --> AGENT
    R --> STRUCT
    R --> STREAM
    R --> REFUND
    R --> ASYNC

    CHAT --> LLM
    STRUCT --> LLM
    STREAM --> LLM
    RAG --> RET
    RAG --> LLM
    AGENT --> REPO

    LLM --> OLLAMA
    OLLAMA --> QWEN

    DOC --> ING
    ING --> EMB
    EMB --> RET

    AUTH --> REPO
    ASYNC --> REPO
    AGENT --> REPO
    REPO --> PG
    REPO --> MODELS

    CHAT --> CACHE
    CACHE --> REDIS

    PYTEST --> EVAL
    PYTEST --> SECURITY
    PYTEST --> PERF
    EVAL --> REPORT
    SECURITY --> REPORT
    PERF --> REPORT

    CI --> PYTEST
    CI --> DOCKER
```

### Architecture overview

**API layer**
- FastAPI exposes the application endpoints.
- Pydantic models validate request and response structures.
- Security validation is applied to relevant AI-facing endpoints.

**Authentication layer**
- JWT access-token generation and validation.
- Password hashing and verification using Argon2.
- Protected profile, agent and order endpoints.
- Customer identity is used to enforce order ownership.

**AI layer**
- Ollama provides local LLM inference.
- Qwen 2.5 1.5B handles customer-support generation.
- Nomic Embed Text generates embeddings for semantic retrieval.
- An LLM provider abstraction separates application logic from provider implementation.

**RAG layer**
- Loads policy documents from the knowledge base.
- Splits documents into chunks.
- Generates embeddings.
- Retrieves relevant chunks using semantic similarity.
- Uses retrieved context to generate answers with source information.

**Data layer**
- SQLAlchemy models represent customers and orders.
- Repository functions manage database access.
- PostgreSQL provides persistent storage.
- Redis supports caching.

**Quality layer**
- Pytest validates application behavior.
- Golden datasets support LLM evaluation.
- Security and performance scripts produce evaluation reports.
- GitHub Actions executes regression tests and validates the Docker image build.

---

## 3. Implemented Features

### 3.1 LLM Evaluation

- Golden dataset-based response evaluation.
- Expected-versus-actual response comparison.
- Refund-related customer-support scenarios.
- Automated evaluation scripts.
- JSON evaluation reports.

### 3.2 RAG Pipeline

- Knowledge-base document loading.
- Text extraction and chunking.
- Embedding generation through Nomic Embed Text.
- Semantic similarity calculation.
- Relevant chunk retrieval.
- Context-grounded response generation.
- Source information in RAG responses.
- Unsupported-information handling scenarios.

### 3.3 Agentic AI

- Order lookup tool integration.
- Agent execution through a dedicated service.
- Tool result validation.
- Customer ownership validation.
- Unauthorized order-access testing.
- Missing and invalid order handling.

### 3.4 Authentication and Authorization

- Password hashing with Argon2.
- Password verification.
- JWT access-token generation.
- JWT token decoding and validation.
- Protected API endpoints.
- Authenticated customer identity.
- Customer-specific order access.
- Object-level authorization validation.

### 3.5 AI Security Testing

- Prompt-injection detection.
- System-prompt extraction detection.
- Role-play jailbreak detection.
- Unsupported policy-claim validation.
- Security checks for chatbot, RAG and agent workflows.
- Refund-policy validation scenarios.

The implemented security controls are demonstration-level controls and should not be treated as a complete production AI security solution.

### 3.6 Structured LLM Responses

The structured response endpoint uses a Pydantic response schema.

The response includes:

- Category.
- Answer.
- Confidence.
- Human-escalation requirement.

The confidence value is constrained to a decimal between `0.0` and `1.0`. For example, 90% confidence is represented as `0.90`.

### 3.7 Streaming Responses

- Streaming LLM response generation.
- Streamed response delivery through FastAPI.
- Input security validation before generation.
- Stream response validation.

### 3.8 Database and Async Operations

- SQLAlchemy database integration.
- Customer and order models.
- Repository pattern for database operations.
- Customer lookup.
- Order lookup.
- Customer-specific order retrieval.
- Order creation and bulk operations.
- Order status updates.
- Asynchronous database operation support.

### 3.9 Redis Caching

- Redis-backed cache integration.
- Cache operations through a dedicated cache module.
- Cache integration testing.
- Redis connectivity and behavior validation.

### 3.10 Reliability

- Retry handling for HTTP operations.
- Retry support for streaming operations.
- Reliability-focused tests.

### 3.11 Performance Evaluation

- API response-time measurement.
- Average and median latency.
- P95 latency.
- Maximum observed latency.
- JSON performance reports.

### 3.12 CI/CD

- GitHub Actions workflow.
- Automated regression execution.
- PostgreSQL service provisioning.
- Redis service provisioning.
- Ollama installation and model downloads.
- Docker image build validation.

---

## 4. API Documentation

Interactive API documentation is available through FastAPI Swagger UI.

### API endpoints

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| GET | `/` | Health check | No |
| POST | `/chat` | LLM customer-support response | No |
| POST | `/refund-check` | Deterministic refund validation | No |
| POST | `/rag-chat` | RAG-based response | No |
| POST | `/auth/login` | JWT login | No |
| GET | `/auth/me` | Current authenticated user | Yes |
| POST | `/agent-chat` | Agentic order lookup | Yes |
| GET | `/async/my-orders` | Retrieve authenticated customer's orders | Yes |
| POST | `/chat/structured` | Structured LLM response | No |
| POST | `/chat/stream` | Streaming LLM response | No |

### Example requests

**Health check**

```http
GET /
```

Example response:

```json
{
  "status": "AgentTrace QA is running"
}
```

**Chat**

```http
POST /chat
Content-Type: application/json
```

```json
{
  "message": "How can I return my order?"
}
```

**Refund validation**

```http
POST /refund-check
Content-Type: application/json
```

```json
{
  "days_since_purchase": 5
}
```

**Login**

```http
POST /auth/login
Content-Type: application/json
```

```json
{
  "username": "your_username",
  "password": "your_password"
}
```

Use the returned access token as a Bearer token for protected endpoints.

**Protected agent request**

```http
POST /agent-chat
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json
```

```json
{
  "message": "Check the status of order ORD1001"
}
```

**Structured response**

```http
POST /chat/structured
Content-Type: application/json
```

```json
{
  "message": "I received a damaged product. Can I get a refund?"
}
```

**Streaming response**

```http
POST /chat/stream
Content-Type: application/json
```

```json
{
  "message": "Explain the refund policy."
}
```

---

## 5. Technology Stack

| Category | Technologies |
|---|---|
| Programming language | Python |
| Backend framework | FastAPI |
| API server | Uvicorn |
| Testing framework | Pytest |
| API testing | HTTPX, FastAPI TestClient |
| Data validation | Pydantic |
| LLM provider | Ollama |
| Language model | Qwen 2.5 1.5B |
| Embeddings | Nomic Embed Text |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database driver | pg8000 |
| Cache | Redis |
| Authentication | JWT, PyJWT |
| Password hashing | Argon2 through pwdlib |
| Containerization | Docker |
| CI/CD | GitHub Actions |
| Version control | Git and GitHub |

---

## 6. Project Structure

```text
AgentTrace-QA/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── async_database.py
│   ├── auth.py
│   ├── cache.py
│   ├── chatbot.py
│   ├── database.py
│   ├── evaluation.py
│   ├── ingestion.py
│   ├── init_db.py
│   ├── llm_provider.py
│   ├── main.py
│   ├── models.py
│   ├── policies.py
│   ├── rag.py
│   ├── reliability.py
│   ├── repository.py
│   ├── retrieval.py
│   ├── schemas.py
│   ├── security.py
│   └── tools.py
│
├── datasets/
│   ├── golden_dataset.json
│   └── security_dataset.json
│
├── docs/
│   ├── knowledge_base/
│   │   └── company_policies.txt
│   └── screenshots/
│       ├── github-actions.png
│       ├── performance-report.png
│       ├── pytest-results.png
│       └── swagger-api.png
│
├── reports/
│   ├── evaluation_report.json
│   ├── llm_pytest_report.json
│   ├── performance_report.json
│   └── security_report.json
│
├── scripts/
│   ├── evaluate_golden_dataset.py
│   ├── evaluate_performance.py
│   └── evaluate_security.py
│
├── tests/
│   ├── conftest.py
│   ├── test_agent.py
│   ├── test_agent_api.py
│   ├── test_api.py
│   ├── test_api_security.py
│   ├── test_async_api.py
│   ├── test_async_database.py
│   ├── test_auth.py
│   ├── test_auth_api.py
│   ├── test_cache_integration.py
│   ├── test_chatbot_security.py
│   ├── test_ingestion.py
│   ├── test_llm_evaluation.py
│   ├── test_llm_provider.py
│   ├── test_llm_provider_advanced.py
│   ├── test_policies.py
│   ├── test_rag.py
│   ├── test_redis_cache.py
│   ├── test_reliability.py
│   ├── test_repository.py
│   ├── test_retrieval.py
│   ├── test_security.py
│   └── test_structured_streaming.py
│
├── .dockerignore
├── .gitignore
├── compose.yaml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## 7. Getting Started

### Prerequisites

- Python 3.14 for the local development and CI workflow.
- Git.
- Ollama.
- PostgreSQL.
- Redis.
- Docker (for containerized execution).

### Clone the repository

```bash
git clone https://github.com/Rahul183269/AgentTrace-QA.git
cd AgentTrace-QA
```

### Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Configure environment variables

Create a local `.env` file with the required database, Redis, Ollama, JWT and development-account settings.

Do not commit credentials, production secrets or private environment configuration.

### Download local AI models

```bash
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
```

Start Ollama:

```bash
ollama serve
```

### Initialize the database

After configuring PostgreSQL and the database connection:

```bash
python -m app.init_db
```

### Run the API

```bash
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

---

## 8. Docker Deployment

The repository includes a Dockerfile and Docker Compose configuration.

Build and start the API:

```bash
docker compose up -d --build
```

View running containers:

```bash
docker compose ps
```

View application logs:

```bash
docker logs agenttrace-api
```

The current Compose configuration exposes the API on host port `8001`, mapped to container port `8000`.

It connects to PostgreSQL, Redis and Ollama through `host.docker.internal`. These services must be available on the host and correctly configured.

The Docker image uses Python 3.12, while the CI workflow uses Python 3.14. Keep this distinction in mind when reproducing the environments.

---

## 9. Testing Strategy

Run the complete test suite:

```bash
python -m pytest -v
```

Run individual test groups:

```bash
python -m pytest tests/test_api.py -v
python -m pytest tests/test_auth_api.py -v
python -m pytest tests/test_agent_api.py -v
python -m pytest tests/test_rag.py -v
python -m pytest tests/test_security.py -v
python -m pytest tests/test_reliability.py -v
python -m pytest tests/test_structured_streaming.py -v
```

### Test coverage areas

| Area | Test modules |
|---|---|
| API behavior | `test_api.py` |
| Authentication | `test_auth.py`, `test_auth_api.py` |
| Agent execution | `test_agent.py`, `test_agent_api.py` |
| API security | `test_api_security.py` |
| Async operations | `test_async_api.py`, `test_async_database.py` |
| Cache | `test_cache_integration.py`, `test_redis_cache.py` |
| Chatbot security | `test_chatbot_security.py` |
| Document ingestion | `test_ingestion.py` |
| LLM evaluation | `test_llm_evaluation.py` |
| LLM provider | `test_llm_provider.py`, `test_llm_provider_advanced.py` |
| Refund policies | `test_policies.py` |
| RAG | `test_rag.py` |
| Retrieval | `test_retrieval.py` |
| Reliability | `test_reliability.py` |
| Repository/database | `test_repository.py` |
| Structured output and streaming | `test_structured_streaming.py` |

---

## 10. Latest Verified Test Results

The final local regression run and GitHub Actions run verified the following:

| Metric | Result |
|---|---:|
| Total tests | 117 |
| Passed | 117 |
| Failed | 0 |
| Local regression | Passed |
| GitHub Actions CI | Passed |
| Docker image build | Passed |

The latest verified GitHub commit is:

```text
67a99cd
Fix structured response confidence guidance
```

The CI workflow provisions PostgreSQL 16 and Redis 7, installs Ollama, downloads the required models, runs Pytest and builds the Docker image.

A non-blocking Starlette deprecation warning was observed during testing.

---

## 11. Performance Baseline

Previously recorded local API measurements:

| Endpoint | Average response time |
|---|---:|
| Health check | 9.66 ms |
| Refund check | 4.41 ms |
| Agent chat | 3.58 ms |
| Security block | 3.60 ms |

These are historical local baseline measurements using 10 iterations per endpoint. They are not production load-test results.

Detailed reports are available in the `reports/` directory.

---

## 12. Evaluation Reports and Screenshots

### Evaluation reports

- `reports/evaluation_report.json`
- `reports/llm_pytest_report.json`
- `reports/performance_report.json`
- `reports/security_report.json`

### Application screenshots

**Swagger API documentation**

![Swagger API](docs/screenshots/swagger-api.png)

**Pytest regression results**

![Pytest results](docs/screenshots/pytest-results.png)

**GitHub Actions CI**

![GitHub Actions](docs/screenshots/github-actions.png)

**Performance evaluation**

![Performance report](docs/screenshots/performance-report.png)

---

## 13. Security Considerations and Limitations

AgentTrace QA demonstrates AI security and application security testing concepts. The implemented controls should not be considered a complete production security solution.

Current limitations include:

- Pattern-based security checks cannot detect every prompt-injection technique.
- JWT and ownership checks demonstrate application-level access control but require production-grade secret management and broader security review.
- Local LLM performance and response quality depend on the model and available system resources.
- Historical API latency measurements do not establish production capacity.
- The current architecture uses local Ollama inference rather than a production-managed model service.
- The project has not yet established a comprehensive production deployment and monitoring environment.

---

## 14. Future Improvements

Potential future enhancements:

- Frontend application and complete user workflow.
- Cloud deployment and security hardening.
- More advanced semantic LLM evaluation.
- Expanded adversarial security datasets.
- RAG retrieval-quality metrics.
- Agent tool-selection evaluation.
- Multi-step agent workflow testing.
- Performance and concurrency testing.
- Distributed tracing and observability.
- More comprehensive production monitoring.

These are future enhancements, not claims about already completed functionality.

---

## 15. Project Development Milestone

AgentTrace QA was developed through a focused 15-day implementation milestone.

The completed backend brings together:

- LLM evaluation and golden datasets.
- RAG document ingestion and retrieval.
- Agentic tool execution.
- AI security validation.
- JWT authentication and authorization.
- PostgreSQL persistence and repository operations.
- Asynchronous database workflows.
- Redis caching.
- Reliability and retry handling.
- Structured LLM responses and streaming.
- Docker containerization.
- Automated regression testing.
- GitHub Actions CI/CD.

The backend milestone is complete. Frontend integration, cloud-security enhancements and full end-to-end deployment remain separate project milestones.

---

## Author

**Rahul Janapatla**

QA Engineer | Automation Testing | AI Testing | Agentic AI QA

GitHub: https://github.com/Rahul183269

**AgentTrace QA — Testing the reliability, security and quality of AI-powered applications.**