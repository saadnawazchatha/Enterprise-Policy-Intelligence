# Enterprise Policy Intelligence

A self-hosted, AI-powered enterprise policy intelligence system leveraging Retrieval-Augmented Generation (RAG) to deliver evidence-grounded answers with verified source citations.

## Key Features

- Intelligent policy question answering
- Local LLM integration
- Hybrid semantic and keyword search
- Document extraction and OCR
- Dynamic policy management and versioning
- Evidence verification and traceable citations
- Self-hosted architecture

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3.12, FastAPI |
| Frontend | React, TypeScript, Vite |
| Database | SQLite, SQLAlchemy |
| Vector Database | Qdrant |
| Document Validation | pypdf, python-docx, Pillow |
| Document Processing | Docling, Tesseract OCR |
| Embeddings | Sentence Transformers |
| LLM Inference | llama.cpp |
| Deployment | Docker |

## Development Progress

**Last Completed Sprint:** 04 — Upload Policies

**Status:** Successfully Completed

**Overall Progress:** 20%

**Next Sprint:** 05 — Read PDF and Word Files

The project follows a structured 20-sprint development
roadmap, with each sprint representing 5% of the
planned project scope.

## Project Structure

```text
Enterprise-Policy-Intelligence/
├── backend/
│   ├── app/
│   │   ├── auth/                  # Authentication and session management
│   │   ├── policies/              # Policy storage, uploads and processing jobs
│   │   ├── config.py              # Application configuration
│   │   └── main.py                # FastAPI entry point
│   ├── scripts/                   # Setup and development utilities
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/            # Authentication and policy upload interfaces
│   │   ├── assets/
│   │   └── App.tsx
│   ├── public/
│   ├── package.json
│   ├── vite.config.ts
│   └── .env.example
├── data/                          # Local persistent storage (Git ignored)
│   ├── policies/                  # Original policy documents
│   ├── auth.sqlite3               # Authentication database
│   └── policy_catalog.sqlite3     # Policy catalog and processing jobs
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
| PDF and Word document extraction | ⏳ Pending |
| OCR integration | ⏳ Pending |
| Traceable document chunking | ⏳ Pending |
| Policy replacement and deletion | ⏳ Pending |
| Hybrid retrieval | ⏳ Pending |
| Local LLM integration | ⏳ Pending |
| Answer and citation verification | ⏳ Pending |
| Deployment | ⏳ Pending |

---
Currently under active development.