# BankFlow --- Project README & Development Handover

> Last updated: 14 December 2026\
> Status: Foundation setup completed; backend implementation has not
> started.

## 1. Project overview

BankFlow is a synthetic multi-agent banking assistant. A React UI sends
requests to a FastAPI backend. The backend performs demo customer
verification, validates and authorizes operations, routes requests
through a LangGraph coordinator, and uses specialized agents and MCP
tools to retrieve or submit banking data stored in Supabase.

This is a demonstration built around the supplied `bankflow.txt`
requirements and Step 14 architecture diagram. It is not a production
banking system.

Planned capabilities: - Customer demo verification using Customer ID +
Full Name. - Chat UI, conversation history and session persistence. -
Account balance/details; transaction history, filtering and
statements. - Card and loan information. - Address change, cheque-book
request and KYC service requests. - Coordinator plus Accounts,
Transaction and Service agents. - Separate Accounts, Transactions and
Services MCP servers. - Banking-policy RAG using `bank_policies.json`. -
PII redaction, authorization and account-ownership checks. -
Observability, token/tool usage tracking, cost estimates and agent
evaluation. - Future CSV/data upload through React UI → FastAPI →
Supabase.

## 2. Locked technology decisions

  -----------------------------------------------------------------------
  Layer                               Technology
  ----------------------------------- -----------------------------------
  Frontend                            React + Vite + npm

  Backend                             Python 3.10.11 + FastAPI

  Database                            Supabase hosted PostgreSQL; no
                                      local PostgreSQL

  Demo identity flow                  Customer ID + Full Name; not secure
                                      authentication

  Database client                     Supabase Python SDK

  LLM                                 Groq API, free tier where available

  Orchestration                       LangGraph

  LLM integration                     LangChain only where useful

  Tool integration                    MCP Python SDK; three separate MCP
                                      servers

  Embeddings                          Local/open-source embedding model

  Vector storage                      Supabase pgvector, after
                                      extension/schema setup

  File storage                        Supabase Storage if required

  Tests                               pytest

  Logging                             Python standard logging initially
  -----------------------------------------------------------------------

### Non-negotiable rules

1.  Supabase cloud is the only database. Do not install/use local
    PostgreSQL.
2.  Existing and future application data must be stored in Supabase.
3.  UI uploads go through FastAPI validation and authorization before
    database writes.
4.  React must not connect to MCP servers or contain privileged keys.
5.  Never expose Groq keys, Supabase service-role keys, database
    passwords or app secrets in frontend code or Git.
6.  The database/service layer is the source of truth. LLMs must not
    invent balances, transactions, ownership or request status.
7.  Agents decide/route work; MCP servers expose scoped tools and
    execute permitted operations.
8.  Implement and verify one step at a time.
9.  Do not install packages or start implementation until the dependency
    plan is agreed.

## 3. Completed work

### 3.1 Root project and frontend

Root folder: `C:\Users\SACHIN\OneDrive\Desktop\Bank Flow`

-   Existing dataset folder: `bankmind_synthetic_dataset`.
-   React frontend created from scratch with Vite:
    -   `npm create vite@latest frontend -- --template react`
    -   `npm install`
    -   `npm run dev`
-   Default Vite starter page opened successfully at
    `http://localhost:5173/`.
-   The frontend is still the starter page. BankFlow UI and API
    integration are not implemented.
-   Node.js: `v22.21.1`
-   npm: `10.9.4`

### 3.2 Supabase project

-   Project name: `bankflow`
-   Region: `ap-south-1` (Mumbai, India)
-   Plan shown: Free / Nano
-   Supabase hosts the PostgreSQL database. No local PostgreSQL server
    is used.
-   Credentials must stay private and must not be added to this README.

### 3.3 Database schema

A SQL script was executed successfully in Supabase SQL Editor:
`Success. No rows returned`.

It created 10 tables:

**Imported banking tables** 1. `customers` 2. `accounts` 3.
`transactions` 4. `cards` 5. `loans` 6. `service_requests`

**Application tables** 7. `chat_sessions` 8. `chat_messages` 9.
`workflow_runs` 10. `audit_logs`

The schema includes keys, foreign keys, indexes,
`customers.auth_user_id` mapping to `auth.users(id)`, initial RLS
policies and grants.

**Security caveat requiring follow-up:** The agreed demo flow is
Customer ID + Full Name matching. This is not secure authentication and
must not be presented as proof of identity or production banking
authentication. RLS policies for Supabase `authenticated` users do not
automatically secure a custom demo flow. If backend code uses the
Supabase service-role key, that key bypasses RLS; enforce ownership
checks in backend services and MCP tool execution. Review and test every
policy before exposing data.

### 3.4 Dataset import and validation

Files in `bankmind_synthetic_dataset`: - `customers.csv` -
`accounts.csv` - `transactions.csv` - `cards.csv` - `loans.csv` -
`service_requests.csv` - `bank_policies.json` - `schema.sql` -
`README.md`

All six CSV files were imported through Supabase Table Editor.

  Supabase table              Rows
  -------------------- -----------
  `customers`                  100
  `accounts`                   127
  `transactions`             5,000
  `cards`                      130
  `loans`                       50
  `service_requests`           200
  **Total**              **5,607**

The user confirmed all six imports completed. The customers import
separately reported 100 rows. A count screenshot showed expected counts
for the other five tables.

Foreign-key validation results:

  Check                                   Result
  ------------------------------------- --------
  Orphan accounts                              0
  Orphan transactions                          0
  Transaction/customer mismatches              0
  Orphan cards                                 0
  Service-request/customer mismatches          0

`bank_policies.json` has not been ingested or embedded; reserve it for
the RAG phase.

### 3.5 Backend scaffolding

The backend folder structure was created and verified using
`tree backend /F`. It contains empty module files/folders for API
routes, core configuration, Supabase repositories, identity, security,
schemas, banking services, Groq provider/prompts, agents, LangGraph, MCP
servers, RAG, session storage, observability, cost tracking, evaluation,
tests and scripts.

**These files are scaffolding only. Their implementation is not
complete.**

### 3.6 Python environment

-   Python: `3.10.11`
-   Virtual environment created at `backend/.venv`.
-   Activation verified; terminal prompt showed `(.venv)`.
-   No Python packages have been installed yet.
-   `requirements.txt` exists but is not yet populated with the final
    compatible dependencies.

## 4. Current root structure

``` text
Bank Flow/
├── bankmind_synthetic_dataset/
│   ├── accounts.csv
│   ├── bank_policies.json
│   ├── cards.csv
│   ├── customers.csv
│   ├── loans.csv
│   ├── README.md
│   ├── schema.sql
│   ├── service_requests.csv
│   └── transactions.csv
├── frontend/
│   └── (Vite React starter; not yet customized)
└── backend/
    ├── .env
    ├── .env.example
    ├── .gitignore
    ├── README.md
    ├── requirements.txt
    ├── app/
    ├── scripts/
    ├── test_data/
    └── tests/
```

## 5. Planned architecture and responsibility boundaries

``` text
React UI
   |
   v
FastAPI API
   |
   +--> Demo customer verification
   +--> Input validation / rate limiting
   +--> PII redaction
   +--> Authorization / ownership checks
   |
   v
LangGraph Coordinator
   |
   +--> Accounts Agent ------> Accounts MCP Server
   +--> Transaction Agent ---> Transactions MCP Server
   +--> Service Agent --------> Services MCP Server
                                  |
                                  v
                         Banking services/repositories
                                  |
                                  v
                         Supabase hosted PostgreSQL

Coordinator/agents also use:
- Groq LLM provider
- Supabase-backed sessions and conversation history
- RAG policy retrieval
- Observability and cost tracking
- Agent evaluation
```

-   **FastAPI:** API entry point, validation, response handling.
-   **Demo verification:** Match Customer ID + Full Name to synthetic
    customer record. Demo-only, not secure authentication.
-   **Authorization:** Check customer/account ownership for every
    sensitive operation. Never trust account IDs supplied by the user or
    LLM as proof of ownership.
-   **Coordinator:** Interpret intent and route to specialized agents.
-   **Accounts Agent:** Balance, account details and account operations.
-   **Transaction Agent:** Transaction search/filtering, details and
    statements.
-   **Service Agent:** Address changes, cheque-book requests and KYC
    updates.
-   **MCP servers:** Expose scoped tools; MCP does not automatically
    provide authorization.
-   **Banking services:** Deterministic business logic. Database results
    are authoritative.
-   **RAG:** Retrieve relevant policy content and ground policy answers.
-   **Session store:** Persist conversation history and inter-agent
    workflow state.
-   **Observability:** Capture request, agent, tool, error and latency
    information without logging secrets or unnecessary PII.
-   **Cost tracker:** Capture provider-reported token usage where
    available, agent runs and tool calls.
-   **Evaluation:** Measure intent/routing/tool accuracy, tool success,
    response correctness, security and latency.

## 6. Full implementation roadmap

Complete each phase only after its tests pass.

### Phase 1 --- Backend environment and dependencies

-   [ ] Check Python 3.10 compatibility and choose compatible dependency
    versions.
-   [ ] Populate `requirements.txt`.
-   [ ] Install packages inside `backend/.venv`.
-   [ ] Verify package imports and versions.
-   [ ] Review `.gitignore` for `.venv`, `.env`, caches and generated
    files.

### Phase 2 --- FastAPI foundation

-   [ ] Implement `app/core/config.py` and environment settings.
-   [ ] Prepare `.env.example` with variable names only.
-   [ ] Configure safe logging and exception handling.
-   [ ] Implement `app/main.py`, API router and versioned routes.
-   [ ] Add health endpoint.
-   [ ] Run FastAPI and verify `/docs`.

### Phase 3 --- Supabase connection and repositories

-   [ ] Configure Supabase URL and backend credentials.
-   [ ] Implement `supabase_client.py`.
-   [ ] Implement repositories for customers, accounts, transactions,
    cards, loans, service requests and conversations.
-   [ ] Test reads against hosted Supabase.
-   [ ] Keep credentials backend-only.
-   [ ] Document service-role usage and enforce ownership checks because
    service-role access bypasses RLS.

### Phase 4 --- Customer demo verification

-   [ ] Define request/response schemas.
-   [ ] Implement `POST /api/v1/customer/verify`.
-   [ ] Accept Customer ID and Full Name.
-   [ ] Match both fields against Supabase.
-   [ ] Return minimal success/failure response.
-   [ ] Create a demo identity/session context after a match.
-   [ ] Label this as demo verification, not secure authentication.
-   [ ] Test valid, invalid and malformed inputs.

### Phase 5 --- Banking services and authorization

-   [ ] Account balance and account details.
-   [ ] Transaction history, filters and details.
-   [ ] Statement request/generation.
-   [ ] Card and loan retrieval.
-   [ ] Address, cheque-book and KYC service-request operations.
-   [ ] Ownership checks for every customer/account operation.
-   [ ] Cross-customer access-denial tests.
-   [ ] Ensure LLM output cannot bypass business rules.

### Phase 6 --- Data ingestion and UI uploads

-   [ ] Define accepted CSV schemas and upload limits.
-   [ ] Implement upload validation and preview.
-   [ ] Implement `data_ingestion_service.py`.
-   [ ] Add authorized upload endpoint.
-   [ ] React sends data to FastAPI; FastAPI validates and writes to
    Supabase.
-   [ ] Add duplicate handling/idempotency and useful error reporting.
-   [ ] Audit upload operations.
-   [ ] Test malformed CSV, missing columns, invalid foreign keys and
    duplicates.
-   [ ] Do not blindly re-import the existing dataset.

### Phase 7 --- Groq LLM integration

-   [ ] Implement provider abstraction in `llm/base.py`.
-   [ ] Implement Groq provider and backend `.env` key.
-   [ ] Select a currently available model compatible with required
    features.
-   [ ] Add prompt templates.
-   [ ] Validate structured outputs and handle malformed responses.
-   [ ] Handle provider rate limits/errors and track usage.
-   [ ] Redact relevant sensitive information before external LLM calls.

### Phase 8 --- MCP servers

-   [ ] Accounts MCP server and scoped tools.
-   [ ] Transactions MCP server and scoped tools.
-   [ ] Services MCP server and scoped tools.
-   [ ] Typed tool inputs/outputs.
-   [ ] Authorization in the tool/service execution path.
-   [ ] Independent MCP tests.
-   [ ] Connect each agent to only its relevant tools.

### Phase 9 --- LangGraph and agents

-   [ ] Define shared graph state.
-   [ ] Implement Coordinator intent understanding.
-   [ ] Implement routing and conditional edges.
-   [ ] Implement Accounts, Transaction and Service agents.
-   [ ] Support multi-intent requests and safe parallel execution.
-   [ ] Aggregate results into final response.
-   [ ] Add retries, timeouts and failure paths.
-   [ ] Test routing and handoffs.

### Phase 10 --- Banking-policy RAG

-   [ ] Inspect `bank_policies.json`.
-   [ ] Load and normalize policy documents.
-   [ ] Chunk documents with metadata.
-   [ ] Select a local/open-source embedding model compatible with the
    environment.
-   [ ] Enable pgvector in Supabase if available.
-   [ ] Create vector schema and indexes.
-   [ ] Embed and store policy chunks.
-   [ ] Implement retrieval and relevance checks.
-   [ ] Ground answers in retrieved policy content.
-   [ ] Test relevant, irrelevant and unsupported questions.

### Phase 11 --- PII and security

-   [ ] Implement PII detection/redaction.
-   [ ] Keep sensitive-value mappings outside LLM context.
-   [ ] Validate user input and uploaded files.
-   [ ] Add rate limiting.
-   [ ] Enforce ownership on every sensitive read/write.
-   [ ] Review Supabase RLS policies and grants.
-   [ ] Keep secrets out of frontend, logs and Git.
-   [ ] Add prompt-injection and tool-abuse tests.
-   [ ] Add confirmation/approval for sensitive service operations where
    appropriate.
-   [ ] Document demo verification limitations.

### Phase 12 --- Session persistence

-   [ ] Implement session manager.
-   [ ] Persist chat sessions and messages in Supabase.
-   [ ] Persist LangGraph workflow/checkpoint state.
-   [ ] Share only necessary state between agents.
-   [ ] Enforce session/customer ownership.
-   [ ] Support history and session resumption.
-   [ ] Test persistence after backend restart.

### Phase 13 --- Observability and cost tracking

-   [ ] Request IDs and structured logs.
-   [ ] Coordinator, agent and MCP traces.
-   [ ] Error, retry and latency tracking.
-   [ ] Groq-reported token usage where available.
-   [ ] Agent execution and MCP tool-call counts.
-   [ ] Estimate cost only when usage/pricing data supports it.
-   [ ] Avoid logging secrets or unnecessary PII.
-   [ ] Basic health and metrics endpoints.

### Phase 14 --- Agent evaluation

-   [ ] Prepare 100--200 synthetic banking queries.
-   [ ] Intent accuracy.
-   [ ] Routing accuracy.
-   [ ] Tool selection accuracy.
-   [ ] Tool success rate.
-   [ ] Response correctness against database results.
-   [ ] Cross-customer authorization/security tests.
-   [ ] Latency measurement.
-   [ ] Save evaluation results and limitations.

### Phase 15 --- React frontend

-   [ ] Replace Vite starter screen with BankFlow UI.
-   [ ] Customer ID + Full Name demo verification form.
-   [ ] Chat interface.
-   [ ] Connect frontend to FastAPI only.
-   [ ] Session history.
-   [ ] Account and transaction result views.
-   [ ] Service-request forms/status.
-   [ ] Authorized dataset upload UI.
-   [ ] Loading, validation, empty and error states.
-   [ ] Responsive layout.
-   [ ] Never expose backend secrets in React.

### Phase 16 --- End-to-end testing and deployment

-   [ ] Verify verification → chat → coordinator → agent → MCP →
    Supabase → response.
-   [ ] Test multi-intent requests.
-   [ ] Test service-request writes.
-   [ ] Test UI CSV upload.
-   [ ] Test cross-customer access denial.
-   [ ] Test provider/API failure handling.
-   [ ] Test session persistence.
-   [ ] Review free-tier and deployment limits.
-   [ ] Deploy only after local tests pass.
-   [ ] Document setup and operations.

## 7. Environment variable template

Put real values in `backend/.env` only. Never put secrets in this
README, source code, screenshots or Git.

``` env
# Supabase
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=

# Groq
GROQ_API_KEY=
GROQ_MODEL=

# Application
APP_ENV=development
APP_HOST=127.0.0.1
APP_PORT=8000
SECRET_KEY=

# Optional: only if a later feature truly needs direct DB connection
SUPABASE_DB_URL=
```

Frontend may contain public configuration such as API base URL. Never
put `SUPABASE_SERVICE_ROLE_KEY`, `GROQ_API_KEY`, database passwords or
`SECRET_KEY` in frontend variables.

## 8. Useful commands

### Frontend

``` powershell
cd frontend
npm install
npm run dev
```

### Backend

``` powershell
cd backend
.\.venv\Scripts\Activate.ps1
python --version
```

After FastAPI implementation:

``` powershell
python -m uvicorn app.main:app --reload
```

Expected API docs after implementation: `http://127.0.0.1:8000/docs`

### Inspect structure

``` powershell
cd ..
tree /F
```

## 9. Known gaps --- do not assume these are complete

-   Backend files are empty scaffolding.
-   Python packages have not been installed.
-   FastAPI app has not been implemented or started.
-   Python-to-Supabase connection has not been tested.
-   Groq integration does not exist yet.
-   MCP servers have not been implemented or started.
-   LangGraph workflow and working agents do not exist yet.
-   RAG ingestion and embeddings have not been created.
-   `bank_policies.json` has not been ingested.
-   Supabase Storage has not been configured.
-   React is still the Vite starter page.
-   React-to-FastAPI integration does not exist.
-   Customer ID + Full Name is a planned demo flow, not secure
    authentication.
-   Supabase RLS policies require review and end-to-end security tests.
-   No production deployment has been completed.

## 10. Immediate next action --- resume here

**Current checkpoint:** `backend/.venv` exists and is activated.

Last verified terminal output:

``` text
Python 3.10.11
(.venv) PS C:\Users\SACHIN\OneDrive\Desktop\Bank Flow\backend>
```

Next: 1. Review Python 3.10 compatibility and choose dependency
versions. 2. Populate `requirements.txt`. 3. Install dependencies inside
`backend/.venv`. 4. Verify imports and versions. 5. Implement
configuration and a minimal FastAPI health endpoint.

Do not jump straight to agents or MCP. First make the backend foundation
run reliably.

## 11. Handover instructions for a future ChatGPT session

1.  Read this README completely before continuing.
2.  Treat completed work as verified history, not as a plan.
3.  Resume from Section 10 unless newer progress is provided.
4.  Ask for terminal output or inspect files before assuming a step
    succeeded.
5.  Give one implementation step at a time, with exact paths and
    commands.
6.  Do not ask the user to repeat information already recorded here.
7.  Keep the stack aligned with the locked technology decisions.
8.  Explain architectural changes and update this README.
9.  Never claim a module is implemented just because its empty file
    exists.
10. Update the progress/checklist after each verified milestone.

**Project principle:** Build a secure, testable and understandable
multi-agent banking demo in small verified steps. Supabase is the single
hosted database; Groq is the LLM provider; FastAPI is the backend
boundary; React communicates with FastAPI, not directly with MCP servers
or privileged database credentials.

 tree backend /F
Folder PATH listing for volume Windows
Volume serial number is 5ED5-8A51
C:\USERS\SACHIN\ONEDRIVE\DESKTOP\BANK FLOW\BACKEND
│   .env
│   .env.example
│   .gitignore
│   README.md
│   requirements.txt
│   
├───app
│   │   main.py
│   │   
│   ├───agents
│   │       accounts_agent.py
│   │       coordinator.py
│   │       service_context.py
│   │       service_agent.py
│   │       transaction_agent.py
│   │       
│   ├───api
│   │   │   router.py
│   │   │   __init__.py
│   │   │   
│   │   └───v1
│   │           accounts.py
|   |           cards.py
│   │           chat.py
│   │           customer.py
│   │           data_upload.py
|   |           loans.py
│   │           services.py
│   │           sessions.py
│   │           transactions.py
│   │           __init__.py
│   │           
│   ├───core
│   │       config.py
│   │       constants.py
│   │       exceptions.py
│   │       logging.py
│   │       __init__.py
│   │       
│   ├───cost_tracker
│   │       cost_calculator.py
│   │       llm_usage.py
│   │       token_tracker.py
│   │       tool_usage.py
│   │       
│   ├───database
│   │   │   supabase_client.py
│   │   │   __init__.py
│   │   │   
│   │   ├───migrations
│   │   └───repositories
│   │           accounts.py
│   │           cards.py
│   │           conversations.py
│   │           customers.py
│   │           loans.py
│   │           service_requests.py
│   │           transactions.py
│   │           
│   ├───evaluation
│   │       evaluator.py
│   │       response_evaluation.py
│   │       routing_evaluation.py
│   │       security_evaluation.py
│   │       tool_evaluation.py
│   │       
│   ├───graph
│   │       conditions.py
│   │       nodes.py
│   │       routing.py
│   │       state.py
│   │       workflow.py
│   │       
│   ├───identity
│   │       customer_verification.py
│   │       identity_context.py
│   │       
│   ├───llm
│   │   │   base.py
│   │   │   groq_provider.py
│   │   │   
│   │   └───prompts
│   │           accounts_agent.txt
│   │           coordinator.txt
│   │           service_agent.txt
│   │           transaction_agent.txt
│   │           
│   ├───mcp_servers
│   │       accounts_server.py
│   │       services_server.py
│   │       transactions_server.py
│   │       
│   ├───observability
│   │       agent_tracer.py
│   │       metrics.py
│   │       request_logger.py
│   │       tool_tracer.py
│   │       
│   ├───rag
│   │       chunking.py
│   │       document_loader.py
│   │       embeddings.py
│   │       pipeline.py
│   │       retriever.py
│   │       vector_store.py
│   │       
│   ├───schemas
│   │       account.py
│   │       chat.py
|   |       card.py
|   |       loan.py
│   │       customer.py
│   │       service_request.py
│   │       transaction.py
│   │       
│   ├───security
│   │       authorization.py
│   │       input_validation.py
│   │       ownership.py
│   │       pii_redaction.py
│   │       rate_limiter.py
│   │       
│   ├───services
│   │       account_service.py
│   │       banking_service.py
│   │       card_service.py
│   │       data_ingestion_service.py
│   │       loan_service.py
│   │       statement_service.py
│   │       transaction_service.py
│   │       
│   └───session_store
│           checkpoint_manager.py
│           conversation_manager.py
│           session_manager.py
│           
├───scripts
│       import_dataset.py
│       import_policies.py
│       validate_database.py
│       
├───tests
│   │   __init__.py
│   │   
│   ├───agents
│   ├───evaluation
│   ├───integration
│   ├───mcp
│   ├───security
│   └───unit
└───test_data
        banking_queries.json
        