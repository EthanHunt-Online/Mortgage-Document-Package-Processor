from sqlalchemy.orm import Session

from app.models import ProcessingException


def record_exception(
    db: Session,
    package_id: str,
    stage: str,
    reason_code: str,
    message: str,
    payload: dict | None = None,
) -> ProcessingException:
    exception = ProcessingException(
        package_id=package_id,
        stage=stage,
        reason_code=reason_code,
        message=message,
        payload=payload or {},
    )
    db.add(exception)
    db.flush()
    return exception
