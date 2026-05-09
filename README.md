# Mortgage Document Package Processor

A FastAPI + Celery + PostgreSQL implementation of a low-cost mortgage document package pipeline. The system keeps expensive LLM calls surgical: OCR, classification, ordering, deduplication, and validation run locally; LLM extraction only runs once per grouped document chunk when enabled.

## Architecture

1. **Ingest**: FastAPI accepts a PDF upload, persists a `mortgage_packages` row, stores the source PDF locally for workers, and queues a Celery job.
2. **Split pages**: `PyMuPDF` renders each PDF page to PNG page artifacts.
3. **OCR**: `pdfplumber` extracts selectable text first; image-only pages fall back to Tesseract OCR.
4. **Classify**: Rule-based labels are included as a local baseline for 1003, W2, paystub, bank statement, credit report, and closing disclosure pages. This module is intentionally swappable for LayoutLMv3 or CLIP.
5. **Group + order**: Pages are grouped by label and ordered by detected page markers before original page order.
6. **Deduplicate**: `imagehash` perceptual hashes flag near-identical pages.
7. **LLM extraction**: Disabled by default. When enabled, one compact JSON prompt is sent per document chunk for name, dates, SSN tail, amounts, and signature presence.
8. **Validate**: Plain Python validation writes reason-coded exceptions for page count, missing signature, duplicate page, and unknown document failures.
9. **Review dashboard**: Next.js lists package statuses, exceptions, and extracted document JSON for human review.

## Local development

```bash
cp .env.example .env
docker compose up --build
```

Services:

- FastAPI: <http://localhost:8000>
- API docs: <http://localhost:8000/docs>
- Next.js dashboard: run from `dashboard/` with `npm install && npm run dev`, then open <http://localhost:3000>
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## API quick start

Upload a mortgage PDF:

```bash
curl -F "file=@package.pdf;type=application/pdf" http://localhost:8000/api/packages
```

List package statuses:

```bash
curl http://localhost:8000/api/packages
```

Fetch details and exceptions:

```bash
curl http://localhost:8000/api/packages/{package_id}
```

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `postgresql+psycopg://mortgage:mortgage@localhost:5432/mortgage` | PostgreSQL connection string |
| `REDIS_URL` | `redis://localhost:6379/0` | Celery broker/result backend |
| `LOCAL_STORAGE_DIR` | `.storage` | Local raw PDF/page artifact storage |
| `ENABLE_LLM` | `false` | Enables OpenAI document-chunk extraction |
| `OPENAI_MODEL` | `gpt-4o-mini` | Model used when LLM extraction is enabled |
| `DUPLICATE_HASH_THRESHOLD` | `5` | Perceptual hash distance for duplicate flags |

## Production notes

- Replace `LocalPageStore` with an S3-backed implementation while keeping the same page artifact URI contract.
- Replace the baseline classifier with a fine-tuned LayoutLMv3 or CLIP service without changing downstream grouping and validation.
- Add Alembic migrations before production deployment; `create_all` is included only to simplify local bootstrapping.
- Run Celery workers independently per stage if OCR/classification scaling needs different CPU/GPU profiles.
