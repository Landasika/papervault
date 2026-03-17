from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import require_api_token
from app.db.session import get_db
from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagOut, TagUpdate

router = APIRouter(prefix='/tags', tags=['tags'], dependencies=[Depends(require_api_token)])


@router.get('', response_model=list[TagOut])
def list_tags(db: Session = Depends(get_db)):
    return db.query(Tag).order_by(Tag.id.desc()).all()


@router.post('', response_model=TagOut)
def create_tag(payload: TagCreate, db: Session = Depends(get_db)):
    exists = db.query(Tag).filter((Tag.name == payload.name) | (Tag.slug == payload.slug)).first()
    if exists:
        raise HTTPException(status_code=409, detail='Tag name or slug already exists')
    item = Tag(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put('/{tag_id}', response_model=TagOut)
def update_tag(tag_id: int, payload: TagUpdate, db: Session = Depends(get_db)):
    item = db.query(Tag).filter(Tag.id == tag_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='Tag not found')

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)

    db.commit()
    db.refresh(item)
    return item


@router.delete('/{tag_id}')
def delete_tag(tag_id: int, db: Session = Depends(get_db)):
    item = db.query(Tag).filter(Tag.id == tag_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='Tag not found')
    db.delete(item)
    db.commit()
    return {'ok': True}
