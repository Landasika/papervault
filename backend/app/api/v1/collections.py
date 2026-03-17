from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import require_api_token
from app.db.session import get_db
from app.models.collection import Collection
from app.schemas.collection import CollectionCreate, CollectionOut, CollectionUpdate

router = APIRouter(prefix='/collections', tags=['collections'], dependencies=[Depends(require_api_token)])


def list_to_str(items: list[str] | None) -> str | None:
    if items is None:
        return None
    return ','.join([x for x in items if x])


def str_to_list(v: str | None) -> list[str]:
    if not v:
        return []
    return [x for x in v.split(',') if x]


def to_out(c: Collection) -> CollectionOut:
    return CollectionOut(id=c.id, name=c.name, description=c.description, paper_ids=str_to_list(c.paper_ids))


@router.get('', response_model=list[CollectionOut])
def list_collections(db: Session = Depends(get_db)):
    items = db.query(Collection).order_by(Collection.id.desc()).all()
    return [to_out(i) for i in items]


@router.post('', response_model=CollectionOut)
def create_collection(payload: CollectionCreate, db: Session = Depends(get_db)):
    exists = db.query(Collection).filter(Collection.name == payload.name).first()
    if exists:
        raise HTTPException(status_code=409, detail='Collection name already exists')
    item = Collection(name=payload.name, description=payload.description, paper_ids=list_to_str(payload.paper_ids))
    db.add(item)
    db.commit()
    db.refresh(item)
    return to_out(item)


@router.put('/{collection_id}', response_model=CollectionOut)
def update_collection(collection_id: int, payload: CollectionUpdate, db: Session = Depends(get_db)):
    item = db.query(Collection).filter(Collection.id == collection_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='Collection not found')

    data = payload.model_dump(exclude_unset=True)
    if 'paper_ids' in data:
        data['paper_ids'] = list_to_str(data['paper_ids'])

    for k, v in data.items():
        setattr(item, k, v)

    db.commit()
    db.refresh(item)
    return to_out(item)


@router.delete('/{collection_id}')
def delete_collection(collection_id: int, db: Session = Depends(get_db)):
    item = db.query(Collection).filter(Collection.id == collection_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='Collection not found')
    db.delete(item)
    db.commit()
    return {'ok': True}
