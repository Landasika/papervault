from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import require_api_token
from app.db.session import get_db
from app.models.activity import UserActivity
from app.schemas.activity import ActivityOut

router = APIRouter(prefix='/activities', tags=['activities'], dependencies=[Depends(require_api_token)])


@router.get('', response_model=list[ActivityOut])
def list_activities(limit: int = 50, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 200))
    return db.query(UserActivity).order_by(UserActivity.id.desc()).limit(limit).all()
