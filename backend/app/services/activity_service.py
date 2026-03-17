from sqlalchemy.orm import Session

from app.models.activity import UserActivity


def log_activity(db: Session, action: str, paper_id: str | None = None, detail: str | None = None, created_by: str = 'user'):
    item = UserActivity(action=action, paper_id=paper_id, detail=detail, created_by=created_by)
    db.add(item)
    db.commit()
