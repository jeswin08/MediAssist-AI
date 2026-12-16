# Architecture

## System boundaries

```mermaid
flowchart LR
  Browser[React SPA] --> N[nginx]
  N -->|static assets and SPA fallback| Browser
  N -->|API and health| F[FastAPI]
  F --> A[JWT and database role checks]
  A --> G[LangGraph]
  A --> CRUD[Appointments and privacy]
  A --> T[BackgroundTasks]
  T --> OCR[Poppler and Tesseract]
  T --> Files[(Private upload volume)]
  T --> W[Public URL reader]
  T --> AI[LangChain adapters]
  G --> AI
  AI --> O[Host Ollama]
  T --> DB[(PostgreSQL and pgvector)]
  G --> DB
  CRUD --> DB
```

React Router separates public, patient and admin pages. TanStack Query owns server state and polls only while work is pending. React Hook Form and Zod validate before submission. The real client uses snake_case JSON, multipart uploads and a session bearer token. The mock client serves isolated UI demos. Speech input and output depend on the browser. Only reviewed text goes to the chat API.

Production uses a single localhost origin. The backend container runs Alembic before Uvicorn and stores files outside nginx. Pydantic settings read the environment. Each HTTP request has a SQLAlchemy session. Background work opens its own session after the originating transaction commits. PostgreSQL provides constraints, transactional changes and vector search without a second database. Health endpoints separate process liveness from model availability.

## Chat sequence

```mermaid
sequenceDiagram
 participant UI as React
 participant API as FastAPI
 participant G as Graph
 participant DB as PostgreSQL
 participant M as Ollama
 UI->>API: POST /api/v1/chat with message and up to six turns
 API->>DB: Verify subject, role and activity
 API->>G: Run with request-scoped session
 alt Emergency or blocked request
 G-->>API: Fixed message
 else Knowledge question
 opt Previous turns
 G->>M: Rewrite follow-up
 end
 G->>M: Embed query
 G->>DB: Cosine nearest neighbors
 alt Relevant chunks
 G->>M: Structured answer and evidence IDs
 G->>G: Validate references and sentence overlap
 G->>M: Verify retained claims when present
 else No evidence
 G->>G: Abstain without answer generation
 end
 G-->>API: Response with server-built citations or abstention
 end
 API->>DB: Store timing, route and flags
 API-->>UI: Plain text, confidence, citations and optional proposal
```

## Graph

```mermaid
flowchart TD
 S[safety_guard] --> R[router]
 R -->|knowledge_question| K[rag_agent]
 R -->|report_question| P[report_agent]
 R -->|find_department| N[navigation_agent]
 R -->|appointment_help| A[appointment_agent]
 R -->|out_of_scope or emergency| F[refusal]
 K & P & N & A & F --> V[verifier]
 V -->|first failed knowledge check| K
 V -->|first failed report check| P
 V -->|accepted or exhausted| O[responder]
```

The router checks fixed high-priority patterns, uses history for standalone questions, and asks the model to classify ambiguous requests. Knowledge and report questions share the same retrieval implementation. Chat cannot look up personal report files. A failed final verification permits one revised generation. An empty or invalid answer already produces abstention. Timings accumulate across repeat visits to a node. No graph checkpoint contains a session, report or transcript.

Directory ranking adds keyword matches to cosine similarity, with keyword fallback if embeddings are unavailable. Search displays the reason and source. The appointment agent invokes two LangChain tools in a fixed sequence. The second accepts a directory match and constructs an in-memory proposal. The patient chooses a date and time in the form. Creating a draft and approving it require separate requests. A row lock serializes competing transitions.

## Storage

```mermaid
erDiagram
 USERS ||--o{ REPORTS : owns
 USERS ||--o{ APPOINTMENTS : owns
 DEPARTMENTS ||--o{ APPOINTMENTS : receives
 USERS o|--o{ USAGE_LOGS : generates
 USERS o|--o{ SOURCES : adds
 SOURCES ||--o{ KNOWLEDGE_CHUNKS : contains
 USERS o|--o{ AUDIT_LOGS : acts
 USERS {
 uuid id PK
 string email UK
 string hashed_password
 string role
 }
 REPORTS {
 uuid id PK
 uuid user_id FK
 string stored_path
 jsonb explanation
 }
 DEPARTMENTS {
 uuid id PK
 string name
 vector embedding
 }
 APPOINTMENTS {
 uuid id PK
 uuid user_id FK
 uuid department_id FK
 string status
 }
 SOURCES {
 uuid id PK
 uuid added_by FK
 string status
 }
 KNOWLEDGE_CHUNKS {
 uuid id PK
 uuid source_id FK
 vector embedding
 jsonb metadata
 }
 USAGE_LOGS {
 uuid id PK
 uuid user_id FK
 jsonb trace
 }
 AUDIT_LOGS {
 uuid id PK
 uuid actor FK
 uuid source_id
 string action
 }
```

Source deletion cascades to chunks. Audit events retain the source identifier after deletion. Account deletion removes owned reports, files, appointments and usage, and clears attribution on shared sources and audits. Export excludes password hashes, raw file bytes, bearer tokens and internal paths.

## Ingestion and reports

```mermaid
flowchart LR
 URL[Public HTTP or HTTPS] --> IP[Validate IP and pin connection]
 IP --> HTML[Extract main text]
 File[PDF TXT MD] --> Checks[Size and format checks]
 Checks --> Text[Read pages or OCR]
 HTML & Text --> Clean[Normalize whitespace]
 Clean --> Split[Overlapping chunks]
 Split --> Batch[Embed batches of 16]
 Batch --> Replace[Replace chunks in a transaction]
 Replace --> Index[HNSW cosine index]
 Batch -. failure .-> Failed[Record failed status]
```

The corpus script reads front matter and reuses source URLs, then updates department vectors. External links are never ingested automatically. Only indexed sources participate in retrieval. A failed refresh hides the last version from search until reindex succeeds. HNSW trades additional storage and approximate recall for fast similarity search. A change in embedding dimension requires a migration and reindex.

Reports follow a separate path. Native PDF text takes precedence over OCR. Raster pages use grayscale and contrast adjustment. Regex parsing precedes a structured fallback that checks literal fields against the input. Decimal arithmetic computes inclusive intervals and strict inequalities. Only test names enter educational retrieval. Reports never enter the shared index. OCR and the model can make mistakes, so the table preserves the printed range and marks unreadable comparisons unknown.

Monitoring uses JSON request summaries, aggregate SQL queries and a recent flagged-response view. BackgroundTasks and rate counters are intentionally local to the process. A durable queue and coordinated counters are needed for multiple replicas.
