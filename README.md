# Enterprise Policy Intelligence

A self-hosted, AI-powered enterprise policy intelligence system being developed using Retrieval-Augmented Generation (RAG) to deliver evidence-grounded answers with verified source citations.

The system is designed to help organizations manage internal policies, extract document contents, retrieve relevant information, and generate accurate answers using locally hosted AI models. The current milestone provides document ingestion, traceable evidence, local indexing, publication, revision, withdrawal and question-driven hybrid evidence retrieval. A configurable local answering-model adapter has been implemented and its mocked contract tests are available. Live model setup and inference verification are the remaining Sprint 12 acceptance steps; end-to-end policy-only answer generation is scheduled for Sprint 13.

## Development Progress

| Metric | Status |
|---|---|
| Current Version | 0.12.0 |
| Last Completed Sprint | 11 — Retrieve Relevant Evidence |
| Current Sprint | 12 — Make the Answering Model Swappable |
| Current Checkpoint | Step 2D — Model adapter acceptance testing |
| Next Step | 2E — Local LLM setup and live model probe |
| Total Sprints | 20 |
| Completed Sprints | 11 |
| Remaining Sprints | 9 (including Sprint 12 in progress) |
| Overall Progress | 55% |
| Sprint 12 Target | 60% |
| Development Status | Under Active Development |

**Overall Progress**

`███████████░░░░░░░░░` **55%**

The project follows a structured 20-sprint development roadmap, with each sprint representing 5% of the planned project scope. Progress is counted by completed sprints, not by the configured application version. This checkpoint assumes the Sprint 11 acceptance and regression tests passed locally; Sprint 12 remains in progress until the live model probe passes.

## Project Objectives

- Intelligent policy question answering
- Locally hosted LLM integration
- Hybrid semantic and keyword search
- Automated document extraction and OCR
- Dynamic policy management and versioning
- Evidence verification and traceable citations
- Policy conflict identification
- Prevention of unsupported AI-generated answers
- Configurable and interchangeable AI models
- Self-hosted architecture

## Technology Stack

| Component | Technology | Status |
|---|---|---|
| Backend | Python 3.12, FastAPI, Uvicorn | ✅ Implemented |
| Frontend | React, TypeScript, Vite | ✅ Implemented |
| Database | SQLite, SQLAlchemy | ✅ Implemented |
| Authentication | Argon2id, Server-side Sessions | ✅ Implemented |
| Document Storage | Local Persistent Storage | ✅ Implemented |
| Document Integrity | SHA-256 | ✅ Implemented |
| Document Validation | pypdf, python-docx, Pillow | ✅ Implemented |
| PDF Extraction | pdfplumber | ✅ Implemented |
| Word Extraction | python-docx | ✅ Implemented |
| OCR Engine | Tesseract OCR | ✅ Implemented |
| PDF Rendering | pypdfium2 | ✅ Implemented |
| Document Processing | Python Background Pipeline | ✅ Implemented |
| Test Document Generation | ReportLab | ✅ Implemented |
| Vector Database | Local Qdrant (qdrant-client 1.20.0) | ✅ Implemented |
| Embeddings | FastEmbed 0.9.1, BAAI/bge-small-en-v1.5 (384 dimensions, CPU) | ✅ Implemented |
| Keyword Index | SQLite FTS5 / BM25 | ✅ Implemented |
| Hybrid Evidence Retrieval | BM25 + cosine similarity + Reciprocal Rank Fusion (RRF) | ✅ Implemented |
| Index Access Coordination | Python thread lock + Windows reader.lock | ✅ Implemented |
| Answering Model Adapter | HTTPX, Pydantic, configurable local chat contract | ✅ Implemented |
| LLM Inference | llama.cpp / compatible local server; planned SmolLM3-3B | 🔄 Live setup and verification pending |
| Deployment | Docker | ⏳ Planned |

## System Architecture

```text
                         React Frontend
                   Public Reader / Manager
                                |
                             FastAPI
                                |
            +-------------------+-------------------+
            |                   |                   |
      Authentication      Policy Catalog      Document Storage
         SQLite          SQLite / FTS5         Original Files
                                |
                        Processing Job Queue
                                |
                    Background Pipeline Worker
                                |
                   PDF / Word / Image Extraction
                         + Local Tesseract OCR
                                |
                       Structured JSON Layouts
                                |
                    Traceable Passage Generation
                                |
                +---------------+---------------+
                |                               |
         FastEmbed / BGE                  SQLite FTS5
         Local Qdrant Vectors             Keyword Index
                |                               |
                +---------------+---------------+
                                |
                    Verified Version Publication
                                |
                    Current Policies / Evidence
                                |
                  Hybrid Evidence Retrieval (RRF)
                    POST /api/retrieve (Implemented)
                                |
                  Configurable Local Model Adapter
                    (Implemented; live probe pending)
                                |
                    Policy-Only Answering (Planned)
                                |
                    Claim / Citation Verification (Planned)
```

Metadata changes preserve policy identity. Replacement documents are processed as separate versions, and withdrawals block new reader requests immediately while the single pipeline worker completes cleanup.

## Implemented Features

### Sprint 01 — Local Project Setup

- Python virtual environment configuration
- FastAPI backend initialization
- React and TypeScript frontend initialization
- Vite development server configuration
- Frontend-backend communication
- Backend health monitoring
- Automatic connection recovery
- Environment-based configuration
- Persistent application data directory

**Status:** ✅ Completed

### Sprint 02 — Single Management Login

- Single manager account
- Argon2id password hashing
- Server-side session management
- Persistent SQLite session storage
- HTTP-only authentication cookies
- Session expiration and invalidation
- Protected management endpoints
- Request origin validation
- Manager login and logout interface
- Automated authentication testing

**Status:** ✅ Completed

### Sprint 03 — Policy Storage

- SQLite policy catalog
- SQLAlchemy database integration
- Permanent policy identifiers
- Unique document version identifiers
- Policy metadata management
- Persistent original document storage
- SHA-256 document integrity verification
- Document processing states
- Active-version tracking
- Separation of management and reader access
- Database transaction handling
- Automated policy storage testing

**Status:** ✅ Completed

### Sprint 04 — Upload Policies

- Authenticated policy uploads
- PDF document support
- DOCX document support
- PNG and JPEG image support
- Actual file format validation
- Document readability validation
- Configurable upload size restrictions
- Empty and corrupted document rejection
- Duplicate submission prevention
- Concurrent duplicate submission handling
- Persistent processing job queue
- Processing job status tracking
- React document upload interface
- Automated upload testing

**Status:** ✅ Completed

### Sprint 05 — Read PDF and Word Files

- Native PDF text extraction
- Word document text extraction
- Document reading-order preservation
- Heading extraction
- Paragraph extraction
- List extraction
- Structured table extraction
- Table header and row preservation
- PDF page number tracking
- PDF bounding box coordinates
- Word heading hierarchy tracking
- Word paragraph and table positions
- Structured JSON layout generation
- Persistent extraction records
- Background document processing
- Document checksum validation before extraction
- Manager-only extraction endpoints
- Automated document extraction testing

**Status:** ✅ Completed

### Sprint 06 — Read Scanned Policies

- Local Tesseract OCR integration
- Scanned PDF processing
- Standalone PNG and JPEG processing
- Mixed digital and scanned PDF handling
- Automatic OCR page selection
- Image preprocessing
- OCR confidence measurement
- Low-confidence text identification
- Blank and unreadable page detection
- Page-specific review messages
- Document review states
- Failed processing job recovery
- Interrupted processing job recovery
- Processing retry support
- Manager extraction results interface
- Extracted evidence preview
- Automated OCR and recovery testing

**Status:** ✅ Completed

### Sprint 07 — Create Traceable Passages

- Deterministic, version-specific passage identifiers and repeatable generation
- Passage splitting with overlap (360-character limit and 42-character overlap)
- PDF page and document block references, heading paths and table coordinates
- Table header and cell preservation, rule and exception linking
- Persistent passage storage in the existing SQLite catalog
- Manager-only evidence previews and original file access before publication
- Version-aware public source endpoints and original PDF page links
- Isolated passage and source-access acceptance tests

**Status:** ✅ Completed

### Sprint 08 — Build the Search Index

- Local persistent Qdrant vector collection with cosine similarity
- CPU-based FastEmbed encoding with BAAI/bge-small-en-v1.5 (384 dimensions)
- Cached model weights and local policy-text processing
- SQLite FTS5 keyword index with BM25 ranking support
- Passage-level vector manifests, attempt and content integrity verification
- Transactional publication only after semantic and keyword index checks
- Single-worker pipeline with watch, retry and catalog-check commands
- Partial-index recovery and isolated publication/index tests

**Status:** ✅ Completed

### Sprint 09 — Edit and Replace Policies

- Authenticated title and description editing without creating a version
- Validated replacement uploads under the same permanent policy identity
- Active-version confirmation and stale request rejection
- Pending replacement conflict and duplicate active-file protection
- Independent extraction and indexing of replacement versions
- Atomic active-version switch after verified publication
- Preservation of the prior active policy on failed replacements
- Superseded version history and HTTP 409 responses for superseded public sources
- Removal of superseded keyword entries; historical vectors are not reader-visible sources
- Isolated metadata, replacement and regression tests

**Status:** ✅ Completed

### Sprint 10 — Delete Policies

- Manager-confirmed withdrawal using exact policy ID and expected active version
- Immediate removal from public listings and HTTP 410 for withdrawn source links
- Transactional clearing of active pointer and keyword entries
- Cancellation of queued/running jobs and prevention of late publication
- Background cleanup of all versions, vectors, files, passages, readings and catalog records
- UUID-based path validation and symlink/junction checks
- Persistent withdrawal markers and restart-safe, repeatable cleanup
- Public React policy reader, passage viewer, related evidence and original source links
- Management UI for metadata editing, replacement, version inspection and withdrawal
- Isolated interruption-recovery, authorization and deletion tests

**Status:** ✅ Completed

### Sprint 11 — Retrieve Relevant Evidence

- Public question-driven evidence retrieval through `POST /api/retrieve`
- Hybrid retrieval using SQLite FTS5/BM25 and Qdrant cosine similarity
- Reciprocal rank fusion (RRF) with rank constant 60
- Safe keyword query construction, stop-word filtering and bounded search terms
- Up to 24 candidates per search method, six primary passages and 14 total passages including related evidence
- Initial semantic similarity threshold of 0.55, subject to evaluation on reference questions
- Linked rule, exception and passage-fragment expansion within the same document version
- Current ready-version filtering; pending, superseded and withdrawn evidence excluded
- Vector payload, extraction-attempt and passage SHA-256 digest validation against SQLite
- Catalog snapshot and evidence revalidation before returning results
- Shared thread/process locking for local Qdrant; worker releases the store between cycles
- HTTP 409 on concurrent library changes, HTTP 503 on busy or unavailable search, HTTP 422 for invalid questions
- Isolated acceptance tests for exact search, paraphrases, related passages, safe queries and policy lifecycle filtering

**Status:** ✅ Completed (subject to local acceptance results)

### Sprint 12 — Make the Answering Model Swappable

- Standard `AnswerModel` protocol with `draft(question, excerpts)`
- Configurable local HTTP chat adapter using an OpenAI-compatible `/v1/chat/completions` contract
- Separate answering-model and embedding-model configurations; changing the answering model does not require reindexing
- Environment-controlled endpoint, model identifier, context budget, output limit and HTTP timeout
- Strict Pydantic `Draft` and `Claim` schemas; at most five claims per draft
- Supported statuses: `answer`, `no_answer`, `clarify` and `conflict`
- Exact excerpt quotation and temporary evidence-reference contract; backend citation resolution follows in later sprints
- Conservative serialized-byte context budget with reserved completion/framing space; actual token limits are enforced by the model server
- Literal loopback HTTP only, with redirects and environment proxies disabled
- Fail-closed handling of invalid JSON, malformed/truncated replies and HTTP failures
- Mocked two-model configuration tests and unchanged vector-manifest checks
- Standalone live model probe for covered and uncovered fictional questions

**Status:** 🔄 Adapter and tests implemented; live local model setup and acceptance pending (Step 2E)

The Step 2D test uses mocked HTTP responses, not two real LLMs. The adapter is not yet connected to a public answer-generation endpoint. Full two-real-model comparison is scheduled for Sprint 18.

## Supported Document Formats

| Format | Upload | Extraction | OCR |
|---|---|---|---|
| PDF (Digital) | ✅ | ✅ | When required |
| PDF (Scanned) | ✅ | ✅ | ✅ |
| PDF (Mixed) | ✅ | ✅ | ✅ |
| DOCX | ✅ | ✅ | — |
| PNG | ✅ | ✅ | ✅ |
| JPG | ✅ | ✅ | ✅ |
| JPEG | ✅ | ✅ | ✅ |

The current extraction implementation targets English-language policies, standard Word documents, single-column PDFs and structured tables.

Complex document layouts and uncertain OCR results may require manual review.

## Document Processing Workflow

```text
Manager Upload / Replacement
           |
    Validate File and Checksum
           |
    Store Original / Queue Job
           |
   Single Background Pipeline
           |
    Native Extraction / OCR
           |
     Structured JSON Layout
           |
      +----+------------------+
      |                       |
   Extracted            Failed / Needs Review
      |                       |
      |                 No New Publication
      v
   Traceable Passages
      |
   Vector and Keyword Indexes
      |
   Verify Index Completeness
      |
   Atomic Active Version Publication
      |
   Public Reader / Source Links
```

A replacement retains the previous active version until the new version is verified. A withdrawal immediately blocks reader access, then the worker removes all data belonging to that policy while retaining a withdrawal marker.

## Hybrid Evidence Retrieval Workflow

```text
Reader Question (1–400 characters)
              |
      Validate / Normalize
              |
   Acquire Shared Index Lock
              |
   Read Current Published Versions
              |
     +--------+---------+
     |                  |
 SQLite FTS5/BM25   BGE Query Embedding
 Keyword Ranking    Qdrant Cosine Ranking
     |                  |
     +--------+---------+
              |
     Reciprocal Rank Fusion
              |
    Select Primary Passages
    Expand Related Evidence
              |
    Revalidate Catalog / Sources
              |
    Release Local Qdrant Lock
              |
     Evidence JSON + Source Links
```

| Retrieval setting | Initial value |
|---|---:|
| Candidate pool per ranking | 24 |
| Maximum primary passages | 6 |
| Maximum total passages | 14 |
| Semantic similarity threshold | 0.55 |
| RRF rank constant | 60 |
| Maximum unique search terms | 24 |
| Default lock acquisition timeout (seconds) | 20 |

The semantic and keyword rankings are combined by rank rather than comparing their raw scores. Retrieval validates vector metadata and returns text from the authoritative SQLite catalog. Revalidation helps detect changes during a request; it does not guarantee that the library cannot change after the response. Retrieval relevance and exact quotations alone do not establish factual answer correctness.

## Local Answering Model Contract

The answering model is separate from BGE-small-en-v1.5. `app/qa/model.py` defines a configurable adapter and a strict draft format, for example:

```json
{
  "status": "answer",
  "claims": [
    {
      "ref": "E1",
      "quote": "Submit test forms within 42 calendar days."
    }
  ]
}
```

The example uses fictional probe text. References such as `E1` are request-local labels, not permanent citation identifiers. The model is instructed to copy complete excerpts and abstain when unsupported. The adapter checks response structure, not whether a claim answers the question or matches a stored passage; independent claim and citation checks are subsequent milestones. No external model service is used.

## Document Processing States

### Processing Job States

| State | Description |
|---|---|
| `queued` | Document is waiting for processing |
| `running` | Background worker is processing the document |
| `succeeded` | The processing operation completed |
| `failed` | Processing encountered an error |
| `cancelled` | Processing was cancelled |

### Extraction States

| State | Description |
|---|---|
| `extracted` | Document content was successfully extracted |
| `review` | Document requires manual inspection |

### Policy Version States

| State | Description |
|---|---|
| `pending` | Document is awaiting further processing or publication |
| `processing` | Document is currently being processed |
| `ready` | Document has been indexed and is eligible for current reader access when active |
| `failed` | Document processing failed |
| `superseded` | A newer version has replaced this version |

Extracted documents remain private until the pipeline verifies both indexes and switches the active pointer. Superseded public evidence returns HTTP 409; withdrawn evidence returns HTTP 410. Failed or review-required versions are not published.

## Project Structure

```text
Enterprise-Policy-Intelligence/
├── backend/
│   ├── app/
│   │   ├── auth/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py
│   │   │   ├── security.py
│   │   │   └── sessions.py
│   │   │
│   │   ├── policies/
│   │   │   ├── __init__.py
│   │   │   ├── access.py
│   │   │   ├── catalog.py
│   │   │   ├── edits.py
│   │   │   ├── database.py
│   │   │   ├── models.py
│   │   │   ├── passages.py
│   │   │   ├── pipeline.py
│   │   │   ├── readers.py
│   │   │   ├── results.py
│   │   │   ├── routes.py
│   │   │   ├── scan.py
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   ├── sources.py
│   │   │   ├── storage.py
│   │   │   ├── uploads.py
│   │   │   ├── validation.py
│   │   │   ├── vectors.py
│   │   │   ├── withdraw.py
│   │   │   └── worker.py
│   │   │
│   │   ├── qa/
│   │   │   ├── __init__.py
│   │   │   ├── retrieval.py
│   │   │   ├── routes.py
│   │   │   └── model.py
│   │   │
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── main.py
│   │
│   ├── scripts/
│   │   ├── setup_manager.py
│   │   ├── seed_policy.py
│   │   ├── reset_demo.py
│   │   ├── make_policies.py
│   │   ├── revision_samples.py
│   │   └── model_probe.py
│   │
│   ├── tests/
│   │   ├── rig.py
│   │   ├── sprint07_test.py
│   │   ├── sprint08_test.py
│   │   ├── sprint09_test.py
│   │   ├── sprint10_test.py
│   │   ├── sprint11_test.py
│   │   └── sprint12_test.py
│   │
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ManagerPanel.tsx
│   │   │   ├── ManagerPanel.css
│   │   │   ├── PolicyUpload.tsx
│   │   │   ├── PolicyUpload.css
│   │   │   ├── Published.tsx
│   │   │   └── Published.css
│   │   ├── assets/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.tsx
│   │
│   ├── public/
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.ts
│   └── .env.example
│
├── data/                         # Local persistent data (Git ignored)
│   ├── policies/                 # Original documents and extracted layouts
│   ├── demo_pdfs/                # Generated fictional policies
│   ├── practice/                 # Disposable revision samples
│   ├── qdrant/                   # Persistent vector index
│   ├── auth.sqlite3              # Authentication sessions
│   ├── policy_catalog.sqlite3    # Policy catalog and processing records
│   └── reader.lock               # Shared API/worker index lock
│
├── .gitignore
└── README.md
```

## Database Architecture

The application uses two persistent SQLite databases and a local Qdrant vector store.

### Authentication Database

**File:** `auth.sqlite3`

| Table | Purpose |
|---|---|
| `sessions` | Stores manager session information and expiration records |

### Policy Catalog Database

**File:** `policy_catalog.sqlite3`

| Table | Purpose |
|---|---|
| `policies` | Stores permanent policy identities and metadata |
| `policy_versions` | Stores individual policy document versions |
| `processing_jobs` | Stores durable document processing jobs |
| `readings` | Stores extraction results, block counts and review information |
| `passages` | Stores traceable version-specific evidence and related passage IDs |
| `keywords` | SQLite FTS5 virtual table for passage text |
| `withdrawals` | Persistent removal markers and cleanup completion times |

### Local Vector Database

**Directory:** `data/qdrant/`

**Collection:** `bge_small_en_v15_384`

- Model: `BAAI/bge-small-en-v1.5`, encoded locally using FastEmbed on CPU
- Vector size: 384; cosine distance
- Passage-level policy and version identifiers, attempt and content digest metadata
- API retrieval and the single pipeline worker share coordinated, exclusive access to the local vector store; the client closes between worker cycles
- Initial model download is cached in `%LOCALAPPDATA%\PolicyRAG\models` (override with `POLICY_MODEL_CACHE`)

SQLite remains the authoritative source for active versions, publication and withdrawal state. Both indexes are queried by the hybrid retrieval engine. Vector hits are matched to active catalog passages and validated before inclusion.

## Local Installation

### Prerequisites

- Python 3.12
- Node.js and npm
- Tesseract OCR with English language support
- Git
- Windows PowerShell

### 1. Backend Setup

From the project root:

```powershell
Set-Location backend

python -m venv .venv

.\.venv\Scripts\python.exe -m pip install -r requirements.txt

.\.venv\Scripts\python.exe -m pip check
```

Create the local backend environment configuration if it does not already exist.

```powershell
if (-not (Test-Path -LiteralPath ".env")) {
    Copy-Item -LiteralPath ".env.example" -Destination ".env"
}
```

### 2. Environment Configuration

Example backend configuration:

```env
APP_NAME="Enterprise Policy Intelligence"
APP_VERSION=0.12.0
APP_HOST=127.0.0.1
APP_PORT=8000

FRONTEND_URL=http://localhost:5173

DATA_DIR=../data

MANAGER_USERNAME=policy_manager
MANAGER_PASSWORD_HASH=

SESSION_COOKIE_NAME=epi_session
SESSION_DURATION_HOURS=8
SESSION_COOKIE_SECURE=false

MAX_UPLOAD_MB=20

TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe

# Local Answering Model
LLM_ENDPOINT=http://127.0.0.1:8080/v1/chat/completions
LLM_MODEL=policy-local
LLM_CONTEXT_TOKENS=8192
LLM_MAX_TOKENS=1024
LLM_TIMEOUT_SECONDS=180
```

Keep the actual `.env` file excluded from version control. The LLM endpoint must be a literal loopback HTTP address (`127.0.0.1` or `::1`) with the expected chat completions path. The configured model name must match the local server alias. These values prepare the adapter; they do not install or start a model server.

### 3. Manager Account Setup

Run the following command from the backend directory to configure the manager password.

```powershell
.\.venv\Scripts\python.exe -m scripts.setup_manager
```

The setup utility generates an Argon2id password hash and stores it in the local environment configuration.

Running this utility again replaces the existing manager password.

### 4. Verify Tesseract OCR

```powershell
tesseract --version

tesseract --list-langs
```

Confirm that English language data (`eng`) is available.

### 5. Frontend Setup

From the project root:

```powershell
Set-Location frontend

npm.cmd ci

npm.cmd run lint

npm.cmd run build
```

Example frontend environment configuration:

```env
API_PROXY_TARGET=http://127.0.0.1:8000
```

### 6. Embedding Model Setup

No separate Qdrant server or Docker installation is needed for the current Windows development environment. The first embedding operation downloads model weights; subsequent runs reuse the local cache. Policy text is encoded locally.

### 7. Answering Model Setup (Pending — Sprint 12 Step 2E)

The next step is to install a local llama.cpp server and the planned SmolLM3-3B GGUF model, start the server on loopback with the configured alias and context window, then run the live probe. Follow the implementation guide for the exact setup commands. No answering-model weights or binaries are required for the isolated adapter test or for evidence retrieval. Keep downloaded model binaries and weights outside Git.

## Running the Application

Open three separate PowerShell terminals from the project root.

### Terminal 1 — FastAPI Backend

```powershell
Set-Location backend

.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Terminal 2 — Document Processing Worker

```powershell
Set-Location backend

.\.venv\Scripts\python.exe -B -m app.policies.pipeline --watch
```

The pipeline continuously handles withdrawal cleanup, eligible extraction jobs, traceable passages, index verification and publication. It acquires shared index access and closes Qdrant before sleeping between cycles, permitting API retrieval. Do not run the legacy `app.policies.worker` alongside it.

### Terminal 3 — React Frontend

```powershell
Set-Location frontend

npm.cmd run dev
```

### Application URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://127.0.0.1:8000 |
| API Documentation | http://127.0.0.1:8000/docs |
| Backend Health | http://127.0.0.1:8000/api/health |
| Evidence Retrieval (POST) | http://127.0.0.1:8000/api/retrieve |
| Local LLM Endpoint (planned runtime) | http://127.0.0.1:8080/v1/chat/completions |

## Background Pipeline Commands

Run from `backend/` with the virtual environment activated. Stop the continuous pipeline before running any separate pipeline command, including `--check`, to avoid competing for the local Qdrant lock.

```powershell
# Process queued jobs and pending cleanup once
python -B -m app.policies.pipeline

# Continuously process jobs
python -B -m app.policies.pipeline --watch

# Retry eligible failed/review jobs
python -B -m app.policies.pipeline --retry

# Verify active versions, vector and keyword indexes, and cleanup backlog
python -B -m app.policies.pipeline --check
```

`--check` verifies the catalog; it does not run withdrawal cleanup. The older extraction-only worker is retained as a module used by the pipeline, not a second running process.

## API Endpoints

### System

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/api/health` | Backend health status |

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login` | Manager authentication |
| POST | `/api/auth/logout` | Manager logout |
| GET | `/api/auth/session` | Existing session verification |
| GET | `/api/management/status` | Protected management access |

### Policy Management

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/management/policies` | Retrieve policy catalog |
| POST | `/api/management/policies` | Upload a policy document |
| GET | `/api/management/policies/{policy_id}` | Retrieve individual policy |
| GET | `/api/management/policies/jobs/{job_id}` | Retrieve processing job status |
| GET | `/api/management/extractions` | Retrieve extraction summaries |
| GET | `/api/management/extractions/{version_id}` | Retrieve extracted document layout |
| POST | `/api/management/library/{pid}/details` | Edit policy metadata |
| POST | `/api/management/library/{pid}/replace` | Queue a replacement document |
| POST | `/api/management/library/{pid}/withdraw` | Withdraw policy and queue cleanup |
| GET | `/api/management/library/withdrawing` | List pending withdrawals |
| GET | `/api/management/evidence/{pid}/{vid}` | Preview version passages |
| GET | `/api/management/evidence/{pid}/{vid}/{key}` | Preview individual passage |
| GET | `/api/management/evidence/{pid}/{vid}/original` | Open original document privately |

### Reader Access

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/policies` | Retrieve published and active policies |
| GET | `/api/sources/{pid}/{vid}` | Read current version passages |
| GET | `/api/sources/{pid}/{vid}/{key}` | Read individual passage evidence |
| GET | `/api/sources/{pid}/{vid}/original` | Open the current original document |

Management requests require the existing manager session. State-changing management requests use request-origin verification. Replacement requests supply `file` and `expected`; withdrawal requests supply `confirm` (the exact policy UUID) and `expected` (the active version UUID or null). Public evidence returns 404 for unavailable unpublished versions, 409 for superseded versions and 410 for withdrawn policies.

### Question-Driven Evidence Retrieval

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/retrieve` | Retrieve ranked current policy passages and source links |

No manager login is required. The question must contain non-whitespace text and be no longer than 400 characters. Example from PowerShell with the backend running:

```powershell
Invoke-RestMethod -Method Post `
  -Uri 'http://127.0.0.1:8000/api/retrieve' `
  -ContentType 'application/json' `
  -Body (@{ question = 'How long do I have to submit expense claims?' } | ConvertTo-Json)
```

The response contains an `evidence` array (possibly empty), with passage ID, policy and version IDs, title, version number, extraction attempt, body, location, related IDs, original-file link, passage link and primary/keyword/semantic flags. Successful responses set `Cache-Control: no-store`.

| HTTP status | Meaning |
|---|---|
| 200 | Retrieval completed (including no matches) |
| 422 | Invalid question |
| 409 | Library or evidence changed; retry the question |
| 503 | Index busy or retrieval unavailable |

This endpoint returns evidence, not an LLM-generated answer. A question-answering endpoint and question UI are planned for later sprints.

## Demo Policy Library

The development acceptance baseline uses six fictional policies for extraction, indexing, publication and source verification.

| Policy ID | Policy Name | Document Type |
|---|---|---|
| HR-101 | Annual Leave | Digital PDF |
| FIN-202 | Expense Claims | Digital PDF |
| OPS-303 | Remote Work | Digital PDF |
| LND-404 | Learning Budget | Digital PDF |
| TRV-505 | Business Travel | Mixed PDF |
| REC-606 | Records Retention | Scanned PDF |

These reference codes identify the fictional policy documents. The database assigns separate UUIDs to each policy and version.

### Generate Demo Policies

From the backend directory:

```powershell
.\.venv\Scripts\python.exe -m scripts.make_policies
```

Generated documents are stored in:

```text
data/demo_pdfs/
```

Upload each document through the authenticated management interface using its corresponding policy name.

### Verify Demo Policies

After the six demo documents have been uploaded and published by the new pipeline, stop the watch worker and run the following from `backend/`:

```powershell
python -B -m app.policies.pipeline --check
```

Expected baseline:

| Policy | Passages |
|---|---:|
| Annual Leave | 6 |
| Expense Claims | 6 |
| Remote Work | 6 |
| Learning Budget | 6 |
| Business Travel | 7 |
| Records Retention | 1 |
| **Total** | **32** |

```text
CHECK: 6 active / 6 policies, 32 passages, 0 cleanup pending
```

The earlier `scripts.make_policies --verify` check targets the pre-publication Sprint 06 baseline and is not the current publication check.

### Disposable Lifecycle Exercise

Generate two fictional revision PDFs from `backend/`:

```powershell
python -B -m scripts.revision_samples
```

The files `data/practice/practice-30.pdf` and `data/practice/practice-45.pdf` are separate local samples. Upload the first as Practice Filing, edit its title, replace it with the second and withdraw only that disposable policy. Verify that the prior version returns HTTP 409 after replacement and both versions return HTTP 410 after withdrawal. The six baseline policies should remain unchanged. Downloaded copies cannot be recalled.

## Testing and Quality Assurance

The following functionality is covered by the development acceptance tests.

| Testing Area | Status |
|---|---|
| Backend health monitoring | ✅ Completed |
| Manager authentication | ✅ Completed |
| Session management | ✅ Completed |
| Protected API access | ✅ Completed |
| Database persistence | ✅ Completed |
| Document integrity | ✅ Completed |
| File upload validation | ✅ Completed |
| Duplicate upload prevention | ✅ Completed |
| Concurrent upload handling | ✅ Completed |
| PDF text extraction | ✅ Completed |
| Word document extraction | ✅ Completed |
| Table extraction | ✅ Completed |
| Source location tracking | ✅ Completed |
| OCR image processing | ✅ Completed |
| Mixed PDF processing | ✅ Completed |
| Blank page detection | ✅ Completed |
| Low-confidence OCR identification | ✅ Completed |
| Failed job recovery | ✅ Completed |
| Background processing | ✅ Completed |
| Frontend upload workflow | ✅ Completed |
| Demo policy verification | ✅ Completed |

Earlier Sprint 01–06 development tests were archived during the earlier cleanup phase. The Sprint 07–12 test scripts and shared `rig.py` are retained for repeatable regression checks. The following test coverage is included:

| Testing Area | Acceptance coverage |
|---|---|
| Deterministic traceable passages, related exceptions and table evidence | Sprint 07 |
| Private and public source authorization | Sprint 07 |
| Vector and keyword indexing, partial-index rejection and publication | Sprint 08 |
| Metadata edits, failed replacement recovery and superseded links | Sprint 09 |
| Exact withdrawal confirmation, late publication prevention and HTTP 410 | Sprint 10 |
| Interrupted cleanup recovery, filesystem and vector removal, foreign keys | Sprint 10 |
| Public reader and manager lifecycle | Browser walkthrough |
| Exact identifier search, semantic paraphrase, linked exceptions and source access | Sprint 11 |
| FTS expression safety, RRF and active-version filtering before/after replacement and withdrawal | Sprint 11 |
| Two mocked model settings, identical evidence, strict draft shape and unchanged vector manifest | Sprint 12 |
| Simulated HTTP failure and rejection of non-loopback model endpoints | Sprint 12 |
| Covered/uncovered live-model contract probe | Pending — Step 2E |

Stop the API and all workers before running the isolated scripts in separate Python processes. From `backend/` with the virtual environment activated:

```powershell
python -B tests\sprint07_test.py
python -B tests\sprint08_test.py
python -B tests\sprint09_test.py
python -B tests\sprint10_test.py
python -B tests\sprint11_test.py
python -B tests\sprint12_test.py
python -B -m app.policies.pipeline --check
```

Expected acceptance output:

```text
SPRINT 07 PASSED
SPRINT 08 PASSED
SPRINT 09 PASSED
SPRINT 10 PASSED
SPRINT 11 PASSED
SPRINT 12 PASSED
CHECK: 6 active / 6 policies, 32 passages, 0 cleanup pending
```

The Sprint 09 intentional failed replacement is expected. Sprint 10 simulates a cleanup interruption and verifies recovery. The six scripts use temporary catalogs; their policy counts differ from the real six-policy baseline. Sprint 11 uses the actual cached embedding model; Sprint 12 mocks HTTP responses and does not require a live LLM. The messages above are expected acceptance outputs, not independently recorded test results. Stop on any failed assertion.

### Live Model Acceptance (Pending)

Once the local llama.cpp server is installed and running with matching environment settings, run from `backend/`:

```powershell
python -B -m scripts.model_probe
```

Expected final output:

```text
LIVE MODEL PROBE PASSED
```

The probe checks an exact 42-day fictional excerpt for a covered question and requires `no_answer` with no claims for an unrelated parking-fee question. It never opens the policy catalog or vector index. Passing this probe is required before marking Sprint 12 complete; it is not a comprehensive model accuracy test.

From `frontend/`, validate the interface with `npm.cmd run lint` and `npm.cmd run build`. Use the browser lifecycle exercise to verify upload, edit, replace, cancel withdrawal, withdraw, source responses and sign-out.

## Development Roadmap

| Sprint | Description | Progress | Status |
|---|---|---:|---|
| 01 | Local project setup | 5% | ✅ Completed |
| 02 | Single management login | 10% | ✅ Completed |
| 03 | Policy storage | 15% | ✅ Completed |
| 04 | Upload policies | 20% | ✅ Completed |
| 05 | Read PDF and Word files | 25% | ✅ Completed |
| 06 | Read scanned policies | 30% | ✅ Completed |
| 07 | Create traceable passages | 35% | ✅ Completed |
| 08 | Build the search index | 40% | ✅ Completed |
| 09 | Edit and replace policies | 45% | ✅ Completed |
| 10 | Delete policies | 50% | ✅ Completed |
| 11 | Retrieve relevant evidence | 55% | ✅ Completed |
| 12 | Make the answering model swappable | 60% | 🔄 In progress — live probe pending |
| 13 | Generate policy-only answers | 65% | ⏳ Pending |
| 14 | Verify claims and citations | 70% | ⏳ Pending |
| 15 | Build the question page | 75% | ⏳ Pending |
| 16 | Build the management page | 80% | ⏳ Pending |
| 17 | Test the policy lifecycle and answers | 85% | ⏳ Pending |
| 18 | Verify model switching | 90% | ⏳ Pending |
| 19 | Containerize the backend | 95% | ⏳ Pending |
| 20 | Release and verify recovery | 100% | ⏳ Pending |

## Next Development Phase

### Sprint 12 — Step 2E: Configure and Test the Local LLM

- Install and start the planned llama.cpp runtime and SmolLM3-3B GGUF answering model on loopback.
- Confirm the model alias, endpoint, context size and output configuration.
- Run `python -B -m scripts.model_probe` and verify `LIVE MODEL PROBE PASSED`.
- Complete Sprint 12 and advance to 60% only after the adapter and live probe acceptance checks pass.

### Sprint 13 — Generate Policy-Only Answers

After Sprint 12, integrate the retrieved evidence with the model adapter. Planned work includes request-local excerpt labels, policy-only drafting, abstention, source resolution and a public answer endpoint. Sprint 14 will strengthen claim/citation verification and conflict handling; Sprint 15 will add the React question page.

## Current Limitations

- Hybrid retrieval is implemented with initial ranking parameters; relevance and thresholds require broader evaluation.
- The local answering-model adapter and mocked tests are implemented; real llama.cpp inference has not yet been verified at this checkpoint.
- End-to-end policy-only answer generation, claim and citation verification, and conflict detection remain planned.
- The adapter enforces a structured response contract, not semantic correctness or complete resistance to prompt injection.
- The local Qdrant store is serialized across API retrieval and the pipeline; long processing cycles can temporarily make retrieval unavailable.
- The current reader and manager interfaces are interim development interfaces; the full question page and management dashboard are later milestones.
- Complex document layouts and uncertain OCR results can require review.
- The current local development pipeline uses Windows-specific locking and path checks; deployment portability and containerization are later milestones.
- Withdrawal blocks new server requests but cannot recall already downloaded copies.
- Production deployment, backup and disaster recovery verification remain planned.

## Project Status

**Version:** 0.12.0

**Completed Sprints:** 11 / 20 (assuming local Sprint 11 acceptance passed)

**Overall Completion:** 55%

**Remaining Sprints:** 9 (including Sprint 12 in progress)

**Current Checkpoint:** Sprint 12, Step 2D — Model adapter acceptance testing

**Next Step:** Step 2E — Local LLM setup and live model probe

**Next Milestone:** Sprint 12 completion (60%), followed by Sprint 13 — Generate Policy-Only Answers

---

Enterprise Policy Intelligence is currently under active development.
