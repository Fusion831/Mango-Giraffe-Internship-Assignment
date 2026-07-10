# Mango Giraffe Aadhaar eSign Orchestrator

Sandboxed Aadhaar eSign utility. Upload a PDF contract, generate a signing link via [Setu](https://docs.setu.co/data/aadhaar-esign), track signature status in real-time, and download the signed document — with all credential management and file proxying handled exclusively server-side.

![Landing page](images/landingPage.png)

---

## Quick Start

### Prerequisites

- Python 3.13 (pinned in `backend/.python-version`)
- [uv](https://docs.astral.sh/uv/) — Python package and environment manager
- Node.js 20+
- PostgreSQL running locally

### Backend

```bash
cd backend

# Install dependencies and create virtual environment
uv sync

# Create backend/.env with your credentials (see Environment Variables below)
# backend/.env is gitignored — do not commit it

uv run uvicorn app.main:app --reload
```

API docs available at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App available at `http://localhost:3000`.

---

## Environment Variables

Backend reads from `backend/.env` via `pydantic-settings`. Refer to the template in `backend/.env.example` to create your local `backend/.env` file with the following keys:

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string (use asyncpg driver), e.g. `postgresql+asyncpg://postgres:postgres@localhost:5432/mg_assignment` |
| `SETU_BASE_URL` | Setu sandbox base URL, e.g. `https://dg-sandbox.setu.co` |
| `SETU_CLIENT_ID` | Setu client ID |
| `SETU_CLIENT_SECRET` | Setu client secret |
| `SETU_PRODUCT_INSTANCE_ID` | Setu product instance ID |

Frontend reads one optional variable from `frontend/.env.local`:

| Variable | Default |
|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` |

---

## Architecture

### Backend (FastAPI — `backend/app/`)

```
app/
├── main.py            # App factory, CORS middleware, lifespan (DB init + HTTPX teardown)
├── api/
│   ├── router.py      # Mounts /health and /contract routers under /api
│   ├── health.py      # GET /api/health — DB connectivity probe
│   └── contract.py    # POST /upload-contract, GET /signature-status/{id}, GET /download/{id}
├── services/
│   ├── upload.py      # UploadService — PDF validation, Setu upload + signature creation, DB persist
│   ├── status.py      # StatusService — Setu status fetch, DB sync, response mapping
│   └── download.py    # DownloadService — status check, S3 URL fetch, HTTPX proxy stream
├── clients/
│   └── setu.py        # SetuClient — HTTPX async client, auth headers, response parsing, SetuClientError
├── models/
│   └── signature_request.py  # SQLAlchemy ORM model
├── schemas/
│   ├── contract.py    # ContractUploadResponse, SignatureStatusResponse (Pydantic)
│   └── setu.py        # Setu request/response shapes (Pydantic)
├── db/
│   └── session.py     # Async engine, session factory, get_db dependency
└── core/
    └── config.py      # Settings (pydantic-settings), setu_headers property
```

> **Single-signer only.** The upload and status services are built for one signer per document. `UploadService` constructs a single `SignerRequest`, and `StatusService` reads only `signers[0]` from Setu's response. Multi-signer flows are not supported.

### Frontend (Next.js 16 App Router — `frontend/src/`)

```
app/
├── layout.tsx         # Root layout — Inter + Playfair fonts, ToastProvider, noise overlay
├── page.tsx           # / — Hero section, workflow SVG diagram, 4-step cards
├── upload/page.tsx    # /upload — PDF dropzone form, signer details, inline success state
└── status/page.tsx    # /status — Request ID search, recent sidebar, timeline, download

components/
├── FileUpload.tsx     # Drag-and-drop dropzone, client-side PDF validation, page count parsing
├── StatusBadge.tsx    # Status pill — Signed / Pending / Failed with animated dot
├── Navbar.tsx         # Fixed top nav with active route indicator
├── Toast.tsx          # ToastProvider + ToastItem, auto-dismiss at 4s, progress bar
├── LoadingSpinner.tsx # Thin wrapper around Phosphor Spinner icon
└── PageFooter.tsx     # Shared footer rendered by all 3 pages

lib/
├── api.ts             # uploadContract, getSignatureStatus, downloadContract — fetch wrappers
├── animations.ts      # Framer Motion variants: staggerContainer, fadeUp, fadeIn, scaleIn
└── utils.ts           # cn() (clsx + twMerge), saveRecentRequests, loadRecentRequests
```

### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Setu
    participant DB as PostgreSQL

    User->>Frontend: Upload PDF + signer details
    Frontend->>Backend: POST /api/upload-contract (multipart)
    Backend->>Setu: POST /api/documents (PDF bytes)
    Setu-->>Backend: document_id
    Backend->>Setu: POST /api/signature (document_id, signer info)
    Setu-->>Backend: signature_request_id, signer_url
    Backend->>DB: INSERT signature_request row
    Backend-->>Frontend: { signature_request_id, signer_url, status }

    User->>Frontend: Opens signer_url, completes Aadhaar OTP
    Frontend->>Backend: GET /api/signature-status/{id} (polls every 5s)
    Backend->>Setu: GET /api/signature/{id}
    Setu-->>Backend: updated status
    Backend->>DB: UPDATE status if changed
    Backend-->>Frontend: { status, signerStatus, signedAt }

    User->>Frontend: Click "Get signed document"
    Frontend->>Backend: GET /api/download/{id}
    Backend->>Setu: GET /api/signature/{id}/download
    Setu-->>Backend: pre-signed S3 URL
    Backend->>Setu: GET {s3_url} (proxied via HTTPX)
    Setu-->>Backend: PDF bytes
    Backend-->>Frontend: StreamingResponse (application/pdf)
```

---

## Database

PostgreSQL via SQLAlchemy async ORM. Tables are created automatically at startup using `Base.metadata.create_all` — no migration tool is configured.

```sql
-- From app/models/signature_request.py
CREATE TABLE signature_request (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id     VARCHAR(255) NOT NULL,
    signature_request_id VARCHAR(255),
    signer_url      VARCHAR(1024),
    status          VARCHAR(50) DEFAULT 'pending',
    created_at      TIMESTAMPTZ DEFAULT now(),
    updated_at      TIMESTAMPTZ DEFAULT now()
);
```

No indexes, no foreign keys, no Alembic migrations.

---

## API Reference

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | Service info + links to docs and health |
| `GET` | `/api/health` | DB connectivity probe |
| `POST` | `/api/upload-contract` | Upload PDF, initiate Setu eSign session |
| `GET` | `/api/signature-status/{id}` | Fetch + sync latest status from Setu |
| `GET` | `/api/download/{id}` | Proxy-stream the signed PDF from S3 |

Full interactive docs: `http://localhost:8000/docs`

> **Signature placement is hardcoded.** `UploadService` fixes the signature block at `position: bottom-left`, `pages: [1]`, `width: 180`, `height: 60`. There is no API parameter to override this.

---

## Tests

```bash
cd backend
uv run pytest tests/ -v
```

| File | Coverage |
|---|---|
| `tests/test_health.py` | Health endpoint, table auto-creation |
| `tests/test_contract.py` | Upload success/invalid-format, status success/404, download success/not-complete/404/S3-error |

Tests use `TestClient` with mocked `setu_client` and `httpx.AsyncClient` — no live Setu or PostgreSQL calls required.

`test_setu_client.py` at `backend/test_setu_client.py` is a standalone integration script for manually probing the live Setu sandbox. It is not part of the pytest suite and requires real credentials and network access to run.

---

## Security

| Layer | Implementation |
|---|---|
| Setu credentials | Server-side only. Sent as `x-client-id`, `x-client-secret`, `x-product-instance-id` headers by `SetuClient`. Never exposed to the browser. |
| File handling | Backend fetches the pre-signed S3 URL from Setu and proxies bytes to client. The S3 URL is never sent to the frontend. |
| Input validation | Backend: PDF extension check, `raise_for_status()` on all Setu responses. Frontend: MIME type check, 10 MB size limit, 10-digit phone regex. |
| DB queries | Parameterized via SQLAlchemy ORM — no raw SQL string interpolation. |
| CORS | Currently configured as `allow_origins=["*"]`. Restrict to your frontend origin in production. |

**Current secret management:** `backend/.env` is gitignored and read by `pydantic-settings` at startup. In production, replace the `.env` file with environment variable injection from your host (Railway, Render, Fly.io, etc.).

---

## Why This Stack

| Choice | Reason |
|---|---|
| FastAPI | Async request handling, automatic OpenAPI docs, first-class Pydantic integration |
| Next.js 16 App Router | File-based routing, server/client component separation, clean deployment target |
| TypeScript | Static type checking across the frontend as API contracts evolve |
| Tailwind CSS + shadcn/ui | Rapid UI iteration with accessible, composable primitives |
| PostgreSQL | Persistent signature metadata that survives restarts; compatible with Neon for cloud |
| SQLAlchemy (async) | Typed ORM, eliminates raw SQL, integrates with `psycopg` async driver |
| Pydantic | Validates all internal and Setu API contracts at the boundary |
| HTTPX | Async HTTP client for non-blocking Setu API calls and S3 proxy streaming |
| uv | Fast dependency resolution, reproducible lockfile, single tool for venv + install |

---

## Deployment

### Local Docker Orchestration (Recommended)
You can run the entire database, backend, and frontend locally with a single command using Docker Compose:
```bash
docker compose up -d
```
This spins up:
- **PostgreSQL (`mg_postgres`)** on port `5432`
- **FastAPI Backend (`mg_backend`)** on port `8000`
- **Next.js Frontend (`mg_frontend`)** on port `3000`

---

### Cloud Production Deployment
To run in a live production environment:

1. **Database (Neon):**
   - Provision a PostgreSQL 16 project on [Neon.tech](https://neon.tech/).
   - Copy the pooled connection string and change the prefix to `postgresql+asyncpg://`.
   - **Important:** Ensure the URL query parameters are modified from `?sslmode=require&channel_binding=require` to **`?ssl=require`** (since the `asyncpg` driver does not recognize the other parameters).

2. **Backend (Render):**
   - Create a Web Service pointing to your repository.
   - Set the runtime to **Docker** with **Root Directory** as `backend` and **Dockerfile Path** as `Dockerfile`.
   - Change the **Health Check Path** to `/api/health`.
   - Inject the environment variables (`DATABASE_URL`, `SETU_BASE_URL`, `SETU_CLIENT_ID`, `SETU_CLIENT_SECRET`, and `SETU_PRODUCT_INSTANCE_ID`). Enter these as raw plaintext without surrounding quotes.

3. **Frontend (Vercel):**
   - Deploy your project on [Vercel](https://vercel.com/) with **Root Directory** set to `frontend` and the preset as **Next.js**.
   - Set the environment variable `NEXT_PUBLIC_API_URL` to your backend's public Render URL.

---

### ⚠️ Setu Production Go-Live Note
* **Sandbox vs. Production:** Moving this application from the Setu Sandbox to live Production requires **no code changes**. The system is built dynamically; you only need to swap the client credentials on your hosting provider and point `SETU_BASE_URL` to Setu's production gateway (`https://dg.setu.co`).
* **Onboarding & KYC:** Running the eSign flow live with real Aadhaar authentication requires completing the **KYC onboarding and organization verification process** with Setu. You must undergo official onboarding to register your product instance and acquire production API credentials before the service can process live signatures.

---

## License

MIT