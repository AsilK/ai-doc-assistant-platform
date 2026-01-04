# AI Document Adviser

A measurable, defensible, cost-aware AI product for document Q&A with citations.

## Core Product Rules

*   **Answers cite sources**
    Every response includes source chunks or says "I don't know".



*   **Language selection**
    Users can choose English or Turkish.

*   **Local-first AI**
    Ollama is the default ($0 cost). Paid models are opt-in.

## Architecture

The system is split into two main services:

1.  **.NET 8 API (Backend)**
    Handles authentication, business logic, approvals, and metrics.
    *   Database: Postgres (Users, Logs)

2.  **Python FastAPI (AI Service)**
    Handles RAG pipeline, embeddings, and agent logic.
    *   Vector DB: Qdrant
    *   LLM: Ollama (Local) or OpenAI/Anthropic

## Quick Start
1.  Copy the environment file:
    `cp .env.example .env`

2.  Start all services:
    `docker-compose up --build`

3.  Access APIs:
    *   .NET API: http://localhost:5000/swagger
    *   Python API: http://localhost:8001/docs

## Measurable Outcomes

*   **Citation rate**: 100% (Responses with sources / total responses)
*   **"I don't know" accuracy**: >95% (Out-of-scope questions correctly refused)
*   **Faithfulness score**: >0.8 (RAG eval: answer supported by context)
*   **Local model usage**: >90% (Queries using Ollama / total queries)
*   **P95 latency**: <3s (Query response time tracking)

## Project Structure

*   `backend/` - .NET 8 API solution
    *   `DocumentAdviser.Api/` - Web API entry point
    *   `DocumentAdviser.Core/` - Domain entities and interfaces
    *   `DocumentAdviser.Tests/` - Unit tests
*   `ai_service/` - Python FastAPI application
*   `docker-compose.yml` - Infrastructure definition

## Security

*   JWT authentication for all API endpoints
*   Approval workflow for sensitive operations
*   Audit logging for compliance
*   Secrets managed via environment variables

## Cost Awareness

*   **Default**: Ollama (local) = $0
*   **Opt-in**: OpenAI/Anthropic with per-query cost tracking
*   **Dashboard**: Monthly cost reports per user
