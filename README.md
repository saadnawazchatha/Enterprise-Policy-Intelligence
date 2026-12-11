# Enterprise Policy Intelligence

A self-hosted, AI-powered enterprise policy intelligence system being developed using Retrieval-Augmented Generation (RAG) to deliver evidence-grounded answers with verified source citations.

The system is designed to help organizations manage internal policies, extract document contents, retrieve relevant information, and generate accurate answers using locally hosted AI models.

## Development Progress

| Metric | Status |
|---|---|
| Current Version | 0.6.0 |
| Last Completed Sprint | 06 — Read Scanned Policies |
| Next Sprint | 07 — Create Traceable Passages |
| Total Sprints | 20 |
| Completed Sprints | 6 |
| Remaining Sprints | 14 |
| Overall Progress | 30% |
| Development Status | Under Active Development |

**Overall Progress**

`██████░░░░░░░░░░░░░░` **30%**

The project follows a structured 20-sprint development roadmap, with each sprint representing 5% of the planned project scope.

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
| Document Processing | Python Background Worker | ✅ Implemented |
| Test Document Generation | ReportLab | ✅ Implemented |
| Vector Database | Qdrant | ⏳ Planned |
| Embeddings | Sentence Transformers, BGE-small-en-v1.5 | ⏳ Planned |
| Keyword Search | BM25 | ⏳ Planned |
| LLM Inference | llama.cpp | ⏳ Planned |
| Deployment | Docker | ⏳ Planned |

## System Architecture

```text
                    React Frontend
                           |
                           v
                      FastAPI
                           |
          +----------------+----------------+
          |                |                |
          v                v                v
   Authentication    Policy Catalog    Document Storage
          |                |                |
          v                v                v
       SQLite           SQLite        Original Files
                           |
                           v
                  Processing Job Queue
                           |
                           v
                   Background Worker
                           |
             +-------------+-------------+
             |             |             |
             v             v             v
        PDF Reader    Word Reader    OCR Engine
             |             |             |
             +-------------+-------------+
                           |
                           v
                  Structured JSON Layouts
                           |
                           v
                 Document Chunking (Planned)
                           |
                           v
                  Embedding Generation
                           |
                           v
                 Qdrant Vector Database
                           |
                           v
                     Hybrid Retrieval
                           |
                           v
                       Local LLM
                           |
                           v
                  Verified Policy Answers
```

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
Manager Upload
       |
       v
File Validation
       |
       v
Duplicate Detection
       |
       v
Persistent Document Storage
       |
       v
Processing Job Creation
       |
       v
Background Worker
       |
       v
Document Integrity Verification
       |
       v
Native Extraction / OCR
       |
       v
Structured JSON Generation
       |
       +----------------------+
       |                      |
       v                      v
   Extracted              Needs Review
       |
       v
Awaiting Document Chunking
       |
       v
Future Search Indexing
       |
       v
Future Policy Publication
```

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
| `ready` | Document is eligible for publication |
| `failed` | Document processing failed |
| `superseded` | A newer version has replaced this version |

Successfully extracted documents remain pending until the search indexing and publication requirements are completed in Sprint 08.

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
│   │   │   ├── database.py
│   │   │   ├── models.py
│   │   │   ├── readers.py
│   │   │   ├── results.py
│   │   │   ├── routes.py
│   │   │   ├── scan.py
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   ├── storage.py
│   │   │   ├── uploads.py
│   │   │   ├── validation.py
│   │   │   └── worker.py
│   │   │
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── main.py
│   │
│   ├── scripts/
│   │   ├── setup_manager.py
│   │   ├── seed_policy.py
│   │   ├── reset_demo.py
│   │   └── make_policies.py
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
│   │   │   └── PolicyUpload.css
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
│   ├── auth.sqlite3              # Authentication sessions
│   ├── policy_catalog.sqlite3    # Policy catalog and processing records
│   └── reader.lock               # Background worker lock
│
├── .gitignore
└── README.md
```

## Database Architecture

The application currently uses two persistent SQLite databases.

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

### Planned Vector Database

Qdrant is planned for Sprint 08.

It will support storage and retrieval of:

- Document passage embeddings
- Policy identifiers
- Document version identifiers
- Passage identifiers
- Source location metadata
- Semantic search representations

SQLite will continue to manage policy identities, processing records and publication status.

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
APP_VERSION=0.6.0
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
```

Keep the actual `.env` file excluded from version control.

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

.\.venv\Scripts\python.exe -m app.policies.worker --watch
```

The background worker continuously checks for queued processing jobs.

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

## Background Worker Commands

Run these commands from the backend directory.

### Process Pending Documents Once

```powershell
.\.venv\Scripts\python.exe -m app.policies.worker
```

### Continuously Process Documents

```powershell
.\.venv\Scripts\python.exe -m app.policies.worker --watch
```

### Retry Failed Documents and Review Cases

Stop the continuous worker before running this command.

```powershell
.\.venv\Scripts\python.exe -m app.policies.worker --retry
```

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

### Reader Access

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/policies` | Retrieve published and active policies |

## Demo Policy Library

The development environment includes six fictional policies for testing document processing, extraction and future retrieval functionality.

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

After all six documents have been uploaded and processed:

```powershell
.\.venv\Scripts\python.exe -m scripts.make_policies --verify
```

Expected result:

```text
DEMO PASSED: 6 extracted, 0 public
```

The public library remains empty until document indexing and publication are implemented.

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

Sprint-specific development test scripts are archived during the cleanup phase. The demo verification utility remains available for validating the current policy library.

## Development Roadmap

| Sprint | Description | Progress | Status |
|---|---|---:|---|
| 01 | Local project setup | 5% | ✅ Completed |
| 02 | Single management login | 10% | ✅ Completed |
| 03 | Policy storage | 15% | ✅ Completed |
| 04 | Upload policies | 20% | ✅ Completed |
| 05 | Read PDF and Word files | 25% | ✅ Completed |
| 06 | Read scanned policies | 30% | ✅ Completed |
| 07 | Create traceable passages | 35% | 🔜 Next |
| 08 | Build the search index | 40% | ⏳ Pending |
| 09 | Edit and replace policies | 45% | ⏳ Pending |
| 10 | Delete policies | 50% | ⏳ Pending |
| 11 | Retrieve relevant evidence | 55% | ⏳ Pending |
| 12 | Make the answering model swappable | 60% | ⏳ Pending |
| 13 | Generate policy-only answers | 65% | ⏳ Pending |
| 14 | Verify claims and citations | 70% | ⏳ Pending |
| 15 | Build the question page | 75% | ⏳ Pending |
| 16 | Build the management page | 80% | ⏳ Pending |
| 17 | Test the policy lifecycle and answers | 85% | ⏳ Pending |
| 18 | Verify model switching | 90% | ⏳ Pending |
| 19 | Containerize the backend | 95% | ⏳ Pending |
| 20 | Release and verify recovery | 100% | ⏳ Pending |

## Next Development Phase

### Sprint 07 — Create Traceable Passages

The next development phase will transform extracted document layouts into structured, searchable passages.

Planned functionality includes:

- Document chunking
- Configurable passage size
- Passage overlap handling
- Unique passage identifiers
- Policy and version associations
- Heading hierarchy preservation
- PDF page reference preservation
- Word paragraph reference preservation
- Table header and row associations
- Rule and exception linking
- Persistent passage storage
- Passage integrity verification
- Automated chunking tests

These passages will provide the foundation for embedding generation and Qdrant vector database integration in Sprint 08.

## Current Limitations

The following capabilities are scheduled for upcoming development sprints.

- Searchable document chunking
- Vector database integration
- Semantic embedding generation
- Hybrid document retrieval
- Policy replacement and deletion
- Local LLM integration
- AI-powered question answering
- Automated citation verification
- Policy conflict detection
- Complete management dashboard
- Production deployment
- Backup and disaster recovery

## Project Status

**Version:** 0.6.0

**Completed Sprints:** 6 / 20

**Overall Completion:** 30%

**Remaining Sprints:** 14

**Next Milestone:** Sprint 07 — Create Traceable Passages

---

Enterprise Policy Intelligence is currently under active development.