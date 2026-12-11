# Enterprise Policy Intelligence

A self-hosted, AI-powered enterprise policy intelligence system leveraging Retrieval-Augmented Generation (RAG) to deliver evidence-grounded answers with verified source citations.

## Key Features

- Intelligent policy question answering
- Local LLM integration
- Hybrid semantic and keyword search
- Structured document extraction and OCR
- Dynamic policy management and versioning
- Persistent document processing
- Evidence verification and traceable citations
- Self-hosted architecture

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3.12, FastAPI |
| Frontend | React, TypeScript, Vite |
| Database | SQLite, SQLAlchemy |
| Vector Database (Planned) | Qdrant |
| Document Validation | pypdf, python-docx, Pillow |
| Document Extraction | pdfplumber, python-docx |
| OCR (Planned) | Tesseract OCR |
| Automated Testing | Python, ReportLab |
| Embeddings (Planned) | Sentence Transformers |
| LLM Inference (Planned) | llama.cpp |
| Deployment (Planned) | Docker |

## Development Progress

**Last Completed Sprint:** 05 — Read PDF and Word Files

**Status:** Successfully Completed

**Overall Progress:** 25%

**Next Sprint:** 06 — Read Scanned Policies

The project follows a structured 20-sprint development roadmap, with each sprint representing 5% of the planned project scope.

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
│   │   │   ├── scan.py            # OCR placeholder
│   │   │   ├── results.py         # Extraction results and API
│   │   │   └── worker.py          # Document processing worker
│   │   ├── config.py
│   │   └── main.py
│   ├── scripts/                   # Setup and development utilities
│   ├── tests/
│   │   └── sprint05_test.py       # Isolated acceptance testing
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
| OCR integration | ⏳ Pending |
| Frontend extraction results interface | ⏳ Pending |
| Traceable document chunking | ⏳ Pending |
| Policy replacement and deletion | ⏳ Pending |
| Hybrid retrieval | ⏳ Pending |
| Local LLM integration | ⏳ Pending |
| Answer and citation verification | ⏳ Pending |
| Deployment | ⏳ Pending |

## Automated Testing

Sprint 05 introduces isolated acceptance testing using a temporary API, database, manager account and fictional policy documents.

| Test Suite | Result |
|---|---|
| Sprint 02 — Authentication | ✅ 14/14 Passed |
| Sprint 03 — Policy Storage | ✅ 29/29 Passed |
| Sprint 04 — Policy Uploads | ✅ 109/109 Passed |
| Sprint 05 — Document Extraction | ✅ 22/22 Passed |

Sprint 05 tests verify PDF and Word extraction, structured tables, source locations, processing jobs, duplicate handling and publication restrictions.

---

Currently under active development.