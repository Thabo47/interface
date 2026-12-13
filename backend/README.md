# Veri-Fi Backend Foundation

This directory contains the FastAPI/PostgreSQL foundation. The existing React/Vite frontend is not modified.

## Requirements

- Python 3.13 or a supported Python 3 version
- PostgreSQL 15 or newer
- A local Python virtual environment

## PowerShell setup

From the repository root:

```powershell
cd "C:\Users\thabo\Documents\school\year 4\s1\wil_project\interface\backend"
python -m venv .venv
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set:

- `DATABASE_URL` to a real PostgreSQL connection URL.
- `AUTH_SECRET_KEY` to a long random value.
- `CORS_ORIGINS` to the frontend origin.
- `UPLOAD_STORAGE_ROOT` to a private local directory.

Generate a secret:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## PostgreSQL setup

Create a database and role, then set `DATABASE_URL` in `.env`. For example:

```text
postgresql+psycopg://verifi_app:REPLACE_PASSWORD@localhost:5432/verifi
```

Run migrations:

```powershell
alembic -c alembic.ini upgrade head
```

The initial migration creates the foundation tables and seeds the six supported document types and four role codes.

## Start the backend

```powershell
cd "C:\Users\thabo\Documents\school\year 4\s1\wil_project\interface\backend"
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Health endpoint:

```text
GET http://127.0.0.1:8000/api/v1/health
```

## Tests

```powershell
cd "C:\Users\thabo\Documents\school\year 4\s1\wil_project\interface\backend"
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

Tests use an isolated SQLite database. PostgreSQL migration behaviour is covered by Alembic against SQLite in this environment because no PostgreSQL server was available during foundation validation.

## OCR engine

The OCR module is a separate reusable service. It uses:

- Tesseract OCR for recognition.
- OpenCV for document detection and preprocessing.
- PyMuPDF for PDF rasterisation.

The OCR module is not connected to the FastAPI verification endpoint.

Install Tesseract on Windows:

```powershell
winget install --id UB-Mannheim.TesseractOCR --exact --accept-package-agreements --accept-source-agreements
```

If `tesseract` is not on `PATH`, set `TESSERACT_CMD` in `.env`:

```text
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

Run the OCR CLI on a local image or PDF:

```powershell
cd "C:\Users\thabo\Documents\school\year 4\s1\wil_project\interface\backend"
.\.venv\Scripts\Activate.ps1
python -m app.ocr.cli --input "C:\private\samples\document.jpg" --document-type driver_license
```

Run with private debug artifacts:

```powershell
python -m app.ocr.cli --input "C:\private\samples\document.jpg" --document-type driver_license --debug-dir "C:\private\verifi-ocr-debug"
```

Run an evaluation against manually verified ground truth:

```powershell
python -m app.ocr.cli --input "C:\private\samples\document.jpg" --document-type driver_license --ground-truth "C:\private\samples\document.json"
```

Ground-truth JSON format:

```json
{
  "fields": {
    "licence_number": "ABC123",
    "full_name": "Example Name",
    "date_of_birth": null
  },
  "statuses": {
    "date_of_birth": "absent"
  }
}
```

No document layout coordinates are configured because real approved Lesotho document samples were not available. The profiles use label-based region discovery and remain marked `layout_status=unconfirmed`.

The OCR CLI will return an error if a reliable document boundary cannot be detected. It will not extract fields from an incorrectly positioned photograph.

## Foundation scope

Implemented:

- FastAPI application and safe error responses.
- PostgreSQL SQLAlchemy models and Alembic migration.
- Argon2 password hashing.
- JWT authentication and role-authorisation dependency.
- Health endpoint.
- Authenticated document-type endpoint.
- Upload validation and private file-storage foundation.
- Audit-event service.
- Reusable OCR service, preprocessing, document detection, field profiles,
  Tesseract recognition, field validation and evaluation CLI.
- Verification placeholder.

Not implemented:

- Verification rule processing.
- Verification API endpoints.
- Fraud detection.
- Blockchain audit trail.
- Frontend integration.

