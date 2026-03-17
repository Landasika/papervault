from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import require_api_token
from app.db.session import get_db
from app.models.collection import Collection
from app.models.paper import Paper
from app.models.tag import Tag

router = APIRouter(prefix='/stats', tags=['stats'], dependencies=[Depends(require_api_token)])


@router.get('')
def get_stats(db: Session = Depends(get_db)):
    paper_count = db.query(func.count(Paper.id)).scalar() or 0
    tag_count = db.query(func.count(Tag.id)).scalar() or 0
    collection_count = db.query(func.count(Collection.id)).scalar() or 0
    total_bytes = db.query(func.coalesce(func.sum(Paper.file_size), 0)).scalar() or 0
    return {
        'paper_count': paper_count,
        'tag_count': tag_count,
        'collection_count': collection_count,
        'storage_bytes': int(total_bytes),
    }
