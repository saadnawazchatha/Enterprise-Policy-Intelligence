git commit -m "feat: complete Sprint 06 - scanned policy extraction and OCR" -m "Implemented Tesseract OCR for scanned PDF pages, PNG and JPEG documents, mixed PDF extraction, confidence-based review flagging, blank page detection, and processing failure recovery. Successfully passed all 47 Sprint 05 regression and Sprint 06 acceptance checks."

# Enterprise Policy Intelligence

A self-hosted, AI-powered enterprise policy intelligence system leveraging Retrieval-Augmented Generation (RAG) to deliver evidence-grounded answers with verified source citations.

## Key Features

- Intelligent policy question answering
- Local LLM integration
- Hybrid semantic and keyword search
- Structured document extraction
- OCR-based scanned document processing
- Dynamic policy management and versioning
- Persistent document processing and recovery
- Evidence verification and traceable citations
- Self-hosted architecture

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3.12, FastAPI |
| Frontend | React, TypeScript, Vite |
| Database | SQLite, SQLAlchemy |
| Document Validation | pypdf, python-docx, Pillow |
| Document Extraction | pdfplumber, python-docx |
| OCR Engine | Tesseract OCR |
| PDF Rendering | pypdfium2 |
| Image Processing | Pillow |
| Automated Testing | Python, ReportLab |
| Vector Database (Planned) | Qdrant |
| Embeddings (Planned) | Sentence Transformers |
| LLM Inference (Planned) | llama.cpp |
| Deployment (Planned) | Docker |

## Development Progress

**Last Implemented Sprint:** 06 — Read Scanned Policies

**Status:** Backend Implementation and Testing Completed

**Overall Progress:** 30%

**Current Focus:** Frontend extraction integration and website verification

**Next Sprint:** 07 — Create Traceable Passages

The project follows a structured 20-sprint development roadmap,
with each sprint representing 5% of the planned project scope.

## Project Structure

```text
Enterprise-Policy-Intelligence/
├── backend/
│   ├── app/
│   │   ├── auth/                  # Authentication and session management
│   │   ├── policies/
│   │   │   ├── database.py        # Policy database configuration
│   │   │   ├── models.py          # Policy, version and job models
│   │   │   ├── schemas.py         # API response schemas
│   │   │   ├── storage.py         # Original document storage
│   │   │   ├── service.py         # Policy catalog services
│   │   │   ├── validation.py      # Document validation
│   │   │   ├── uploads.py         # Upload and job management
│   │   │   ├── routes.py          # Policy API endpoints
│   │   │   ├── readers.py         # PDF and Word extraction
│   │   │   ├── scan.py            # Tesseract OCR and confidence scoring
│   │   │   ├── results.py         # Extraction results and API
│   │   │   └── worker.py          # Document processing and recovery
│   │   ├── config.py
│   │   └── main.py
│   ├── scripts/                   # Setup and development utilities
│   ├── tests/
│   │   ├── sprint05_test.py       # PDF and Word acceptance tests
│   │   └── sprint06_test.py       # OCR and recovery acceptance tests
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/            # Authentication and policy uploads
│   │   ├── assets/
│   │   └── App.tsx
│   ├── public/
│   ├── package.json
│   ├── vite.config.ts
│   └── .env.example
├── data/                          # Local storage (Git ignored)
│   ├── policies/                  # Originals and extracted JSON layouts
│   ├── auth.sqlite3               # Authentication database
│   └── policy_catalog.sqlite3     # Policy, job and reading records
├── .gitignore
└── README.md
```

## Sprint Roadmap

| Sprint | Description | Status |
|---|---|---|
| 01 | Local Project Setup | ✅ Completed |
| 02 | Single Management Login | ✅ Completed |
| 03 | Policy Storage | ✅ Completed |
| 04 | Upload Policies | ✅ Completed |
| 05 | Read PDF and Word Files | ✅ Completed |
| 06 | Read Scanned Policies | ✅ Backend Tested |
| 07 | Create Traceable Passages | ⏳ Pending |
| 08 | Build Search Index | ⏳ Pending |
| 09 | Edit and Replace Policies | ⏳ Pending |
| 10 | Delete Policies | ⏳ Pending |
| 11 | Retrieve Relevant Evidence | ⏳ Pending |
| 12 | Make Answering Model Swappable | ⏳ Pending |
| 13 | Generate Policy-Only Answers | ⏳ Pending |
| 14 | Verify Claims and Citations | ⏳ Pending |
| 15 | Build Question Page | ⏳ Pending |
| 16 | Build Management Page | ⏳ Pending |
| 17 | Test Lifecycle and Answers | ⏳ Pending |
| 18 | Verify Model Switching | ⏳ Pending |
| 19 | Containerize Backend | ⏳ Pending |
| 20 | Release and Verify Recovery | ⏳ Pending |

## Project Status

| Component | Status |
|---|---|
| Python environment setup | ✅ Completed |
| FastAPI backend initialization | ✅ Completed |
| React frontend initialization | ✅ Completed |
| Frontend-backend integration | ✅ Completed |
| Final foundation testing | ✅ Completed |
| Single management login | ✅ Completed |
| Argon2id password hashing | ✅ Completed |
| Server-side session management | ✅ Completed |
| Protected management endpoints | ✅ Completed |
| Authentication and security testing | ✅ Completed |
| SQLite policy catalog | ✅ Completed |
| SQLAlchemy integration | ✅ Completed |
| Policy and version identifiers | ✅ Completed |
| Persistent document storage | ✅ Completed |
| SHA-256 document integrity | ✅ Completed |
| Processing state management | ✅ Completed |
| Active-version tracking | ✅ Completed |
| Policy storage and regression testing | ✅ Completed |
| PDF, DOCX, PNG and JPEG uploads | ✅ Completed |
| Document format and readability validation | ✅ Completed |
| Configurable upload size restrictions | ✅ Completed |
| Duplicate submission prevention | ✅ Completed |
| Concurrent duplicate prevention | ✅ Completed |
| Persistent processing job queue | ✅ Completed |
| Processing job status tracking | ✅ Completed |
| Frontend policy upload interface | ✅ Completed |
| Automated upload testing | ✅ Completed |
| PDF and Word document extraction | ✅ Completed |
| Heading, paragraph and list extraction | ✅ Completed |
| Structured table extraction | ✅ Completed |
| Document reading order preservation | ✅ Completed |
| Traceable source locations | ✅ Completed |
| Persistent document processing worker | ✅ Completed |
| Extracted layout JSON storage | ✅ Completed |
| Protected extraction endpoints | ✅ Completed |
| Isolated document extraction testing | ✅ Completed |
| Tesseract OCR integration | ✅ Completed |
| Scanned PDF extraction | ✅ Completed |
| PNG and JPEG text extraction | ✅ Completed |
| Mixed PDF document processing | ✅ Completed |
| OCR confidence scoring | ✅ Completed |
| Low-confidence content detection | ✅ Completed |
| Blank page and image detection | ✅ Completed |
| Extraction review flagging | ✅ Completed |
| Interrupted job recovery | ✅ Completed |
| Damaged document detection | ✅ Completed |
| Failed document retry mechanism | ✅ Completed |
| Automated OCR and recovery testing | ✅ Completed |
| Frontend extraction results interface | ⏳ Pending |
| Website extraction verification | ⏳ Pending |
| Traceable document chunking | ⏳ Pending |
| Policy replacement and deletion | ⏳ Pending |
| Hybrid retrieval | ⏳ Pending |
| Local LLM integration | ⏳ Pending |
| Answer and citation verification | ⏳ Pending |
| Deployment | ⏳ Pending |

## Supported Document Processing

| Document Type | Processing Method |
|---|---|
| Native PDF | Structured text and table extraction |
| Word (DOCX) | Structured text and table extraction |
| Scanned PDF | Tesseract OCR |
| Mixed PDF | Native extraction and OCR |
| PNG | Tesseract OCR |
| JPEG | Tesseract OCR |

Low-confidence or unreadable content is flagged for manual review.
Extracted documents remain unpublished until later processing
and publication stages.

## Automated Testing

| Test Suite | Result |
|---|---|
| Sprint 02 — Authentication | ✅ 14/14 Passed |
| Sprint 03 — Policy Storage | ✅ 29/29 Passed |
| Sprint 04 — Policy Uploads | ✅ 109/109 Passed |
| Sprint 05 — Document Extraction | ✅ 22/22 Passed |
| Sprint 06 — OCR and Recovery | ✅ 26/26 Passed |
| Total Recorded Checks | ✅ 200/200 Passed |

Sprint 05 and Sprint 06 use isolated temporary databases,
automatically generated policy documents and temporary manager
credentials to test functionality without modifying existing
application data.

The latest testing confirmed successful native extraction,
OCR recognition, confidence-based review, document integrity
verification and processing recovery.

## Current Limitations

- OCR currently uses English language recognition.
- Scanned tables are extracted as OCR text rather than structured cells.
- Low-confidence content requires manual review.
- Extracted policies are not yet indexed or published.
- Frontend extraction results integration is pending.

---

**Current Backend Version:** 0.6.0

Currently under active development.