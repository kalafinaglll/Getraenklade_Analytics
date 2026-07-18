import hashlib
from datetime import datetime, timezone

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.db import get_db
from backend.app.imports import validate
from backend.app.models import DataImport, DataQualityIssue
from backend.app.schemas import (
    HealthResponse,
    ImportCommitRequest,
    ImportPreviewRequest,
    ImportPreviewResponse,
)

settings = get_settings()
app = FastAPI(title="Beverage Intelligence API", version="0.1.0")


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    return HealthResponse(status="ok", database_configured=bool(settings.database_url))


@app.post("/api/imports/preview", response_model=ImportPreviewResponse, tags=["imports"])
def preview_import(request: ImportPreviewRequest) -> ImportPreviewResponse:
    fields = sorted({key for row in request.rows for key in row})
    return ImportPreviewResponse(
        file_type=request.file_type,
        mapped_fields={field: field for field in fields},
        row_count=len(request.rows),
    )


@app.post("/api/imports/validate", tags=["imports"])
def validate_import(request: ImportPreviewRequest) -> dict[str, object]:
    import csv
    import io

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(request.rows[0]) if request.rows else [])
    if request.rows:
        writer.writeheader()
        writer.writerows(request.rows)
    issues = validate(request.file_type, output.getvalue())
    return {
        "quality_score": 100 if not issues else 0,
        "issues": [issue.__dict__ for issue in issues],
    }


@app.post("/api/imports/commit", tags=["imports"])
def commit_import(request: ImportCommitRequest, db: Session = Depends(get_db)) -> dict[str, object]:
    """Persist one import batch and its quality issues atomically.

    This foundation commits the batch/audit records only; domain row normalization is next.
    """
    import csv
    import io

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(request.rows[0]) if request.rows else [])
    if request.rows:
        writer.writeheader()
        writer.writerows(request.rows)
    content = output.getvalue()
    issues = validate(request.file_type, content)
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    batch = DataImport(
        organization_id=request.organization_id,
        store_id=request.store_id,
        file_type=request.file_type,
        file_sha256=digest,
        status="validated" if not issues else "failed",
        mapping_version=request.mapping_version,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(batch)
    db.flush()
    db.add_all(
        DataQualityIssue(
            organization_id=request.organization_id,
            data_import_id=batch.id,
            row_number=issue.row_number,
            severity=issue.severity,
            rule_code=issue.rule_code,
            message=issue.message,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        for issue in issues
    )
    db.commit()
    return {
        "import_id": batch.id,
        "status": batch.status,
        "quality_score": 100 if not issues else 0,
        "issue_count": len(issues),
    }
