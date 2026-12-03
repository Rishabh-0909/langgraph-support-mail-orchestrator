# Relay — Support Mail Orchestrator

**An AI-powered customer support email automation platform built with LangGraph, RAG, FastAPI and React.**

Relay automates the customer support email workflow by classifying incoming emails, retrieving relevant company knowledge, generating professional responses and evaluating their quality before human approval.

The system uses a multi-agent LangGraph workflow to handle different email categories through different processing paths. Human approval remains part of the response dispatch process.

## Key Features

- **Gmail Integration:** Connect a Gmail account using OAuth 2.0 and synchronize incoming emails.
- **Duplicate Prevention:** Identify previously imported emails using Gmail message IDs.
- **Intelligent Classification:** Categorize emails into product enquiries, customer complaints, customer feedback and unrelated messages.
- **Priority and Sentiment Analysis:** Extract additional information to help prioritize customer conversations.
- **Conditional Agentic Workflow:** Route emails through different processing paths using LangGraph.
- **Retrieval-Augmented Generation:** Generate focused search queries and retrieve relevant company knowledge from ChromaDB.
- **AI Response Generation:** Generate professional, context-aware customer support responses.
- **AI Proofreading:** Evaluate generated responses for factual accuracy, relevance, tone and unsupported claims.
- **Iterative Refinement:** Rewrite rejected responses using proofreader feedback, with a maximum of three attempts.
- **Human-in-the-Loop Review:** Require human approval before dispatching a response.
- **Interactive Dashboard:** Search, filter, inspect, process and review customer conversations.

## Architecture

```mermaid
flowchart TD
    A[Gmail API] --> B[FastAPI Backend]
    B --> C[(PostgreSQL)]
    B --> D[LangGraph Workflow]

    D --> E[Email Classification]

    E -->|Product Enquiry| F[RAG Query Generation]
    F --> G[ChromaDB Retrieval]
    G --> H[Response Writer]

    E -->|Complaint / Feedback| H
    E -->|Unrelated| I[Skip Processing]

    H --> J[AI Proofreader]
    J -->|Needs Improvement| H
    J -->|Approved by AI| K[Human Review]
    J -->|Retry Limit Reached| K

    K -->|Human Approval| L[Gmail Response Dispatch]
    K -->|Rejected| M[Rejected]

    B <--> N[React Dashboard]
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS, Lucide React |
| Backend | Python, FastAPI |
| Agent orchestration | LangGraph, LangChain |
| LLM | Groq API, ChatGroq |
| Embeddings | Google Gemini `gemini-embedding-001` |
| Vector database | ChromaDB |
| Relational database | PostgreSQL, SQLAlchemy |
| Email integration | Gmail API, Google OAuth 2.0 |

## Workflow

### 1. Email ingestion
Relay connects to Gmail through OAuth 2.0, fetches incoming messages and stores them in PostgreSQL. Gmail message IDs are used to prevent duplicate imports.

### 2. Email classification
The classification agent identifies the customer's intent and extracts priority, sentiment and reasoning.

The system supports four categories:

- `product_enquiry`
- `customer_complaint`
- `customer_feedback`
- `unrelated`

### 3. Conditional workflow routing

- **Product enquiries:** Generate focused retrieval queries and search the company knowledge base.
- **Complaints and feedback:** Directly proceed to response generation.
- **Unrelated emails:** Skip response generation.

### 4. Retrieval-Augmented Generation

For product-related emails, Relay uses an LLM to generate focused search queries. Relevant documents are retrieved from ChromaDB using Gemini embeddings.

The retrieved information is supplied to the writer as verified context.

### 5. Response generation and evaluation

The writer generates a customer-facing email using the original message and available knowledge.

A separate proofreader evaluates the response for factual accuracy, relevance, grammar and unsupported claims.

Rejected responses are sent back to the writer with feedback. The workflow allows up to three attempts.

### 6. Human review and dispatch

Responses are flagged for human review. A human reviewer can approve or reject the generated response through the dashboard.

Approval triggers the configured Gmail sending operation.

## Project Structure

```text
langgraph-support-mail-orchestrator/
│
├── backend/
│   ├── graph/
│   │   ├── agents.py
│   │   ├── nodes.py
│   │   ├── prompts.py
│   │   ├── schemas.py
│   │   ├── state.py
│   │   └── workflow.py
│   │
│   ├── models/
│   │   └── email_db.py
│   │
│   ├── services/
│   │   ├── gmail_service.py
│   │   └── knowledge_base.py
│   │
│   ├── main.py
│   ├── load_knowledge.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── ...
│   ├── package.json
│   └── ...
│
├── .gitignore
└── README.md
```

*Adjust this tree to match the final repository.*

## Local Setup

### Prerequisites

- Python 3.11+
- Node.js and npm
- Docker
- Google Cloud project with Gmail API enabled
- Groq API key
- Google AI API key

### 1. Clone the repository

```bash
git clone https://github.com/Rishabh-0909/langgraph-support-mail-orchestrator.git
cd langgraph-support-mail-orchestrator
```

### 2. Configure PostgreSQL

Start a PostgreSQL 16 instance using Docker. Configure its database credentials to match the SQLAlchemy connection settings in the backend.

### 3. Configure the backend

```bash
cd backend
python -m venv venv
```

Activate the environment on Windows:

```cmd
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` and configure the required API keys.

Place your Google OAuth Web Application credentials in `backend/credentials.json`.

Configure the OAuth redirect URI:

```text
http://localhost:8000/auth/google/callback
```

For local development only, start the backend:

```cmd
set OAUTHLIB_INSECURE_TRANSPORT=1
uvicorn main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 4. Initialize the knowledge base

Follow the provided knowledge-base loading script:

```bash
python load_knowledge.py
```

### 5. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local Vite URL displayed in the terminal.

## Security Notes

- Never commit `.env`, `credentials.json` or `token.json`.
- Never expose API keys or OAuth tokens in frontend code.
- Use HTTPS and secure OAuth transport outside local development.
- Review the Gmail permissions requested by the application.
- Keep human approval enabled for outbound customer responses.

## Current Scope and Limitations

- Gmail synchronization is manually initiated.
- The current synchronization implementation fetches a limited batch of emails.
- The application is configured for local development; production deployment and multi-user authentication are not yet established.
- Knowledge-base quality depends on the documents loaded into ChromaDB.
- Database migrations, automated tests, monitoring and production-grade email delivery safeguards are areas for further development.

## Future Improvements

- Background email synchronization and event-driven processing.
- Email thread awareness and conversation history.
- Editable AI-generated responses.
- Agent execution tracing and workflow visualization.
- Better retrieval evaluation and source attribution.
- Authentication and role-based access control.
- Idempotent email dispatch and delivery tracking.
- Docker Compose deployment and CI/CD.
- Analytics for response quality and processing time.

## Author

**Rishabh Jha**

B.Tech — Electrical and Electronics Engineering

[GitHub](https://github.com/Rishabh-0909)

---

*Relay is an AI-assisted support workflow designed to improve response efficiency while keeping humans in control of customer communication.*