import os
from urllib.parse import urlparse
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.security import require_api_token
from app.db.session import get_db
from app.models.paper import Paper
from app.models.tag import Tag
from app.schemas.paper import PaperFetchRequest, PaperListResponse, PaperOut, PaperUpdate
from app.services.activity_service import log_activity
from app.services.paper_service import download_pdf_from_url, list_to_str, save_upload_file, str_to_list

router = APIRouter(prefix='/papers', tags=['papers'], dependencies=[Depends(require_api_token)])


def resolve_tag_names(model: Paper) -> list[str]:
    if getattr(model, 'tags_rel', None):
        return [t.name for t in model.tags_rel]
    return str_to_list(model.tags_text)


def get_or_create_tags(db: Session, names: list[str]) -> list[Tag]:
    result: list[Tag] = []
    for raw in names:
        name = raw.strip()
        if not name:
            continue
        item = db.query(Tag).filter(Tag.name == name).first()
        if not item:
            slug = name.lower().replace(' ', '-')
            item = Tag(name=name, slug=slug)
            db.add(item)
            db.flush()
        result.append(item)
    return result


def to_out(model: Paper) -> PaperOut:
    return PaperOut(
        id=model.id,
        title=model.title,
        authors=str_to_list(model.authors),
        abstract=model.abstract,
        publication_date=model.publication_date,
        venue=model.venue,
        filename=model.filename,
        file_path=model.file_path,
        file_size=model.file_size,
        file_hash=model.file_hash,
        source_url=model.source_url,
        source_domain=model.source_domain,
        doi=model.doi,
        arxiv_id=model.arxiv_id,
        tags=resolve_tag_names(model),
        category=model.category,
        notes=model.notes,
        favorite=model.favorite,
        read_status=model.read_status,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


@router.get('', response_model=PaperListResponse, summary='List papers with pagination and filters')
def list_papers(
    q: str | None = Query(default=None),
    tag: str | None = Query(default=None),
    read_status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Paper)
    if q:
        like = f'%{q}%'
        query = query.filter(or_(Paper.title.ilike(like), Paper.abstract.ilike(like), Paper.authors.ilike(like)))
    if tag:
        query = query.filter(Paper.tags_text.ilike(f'%{tag}%'))
    if read_status:
        query = query.filter(Paper.read_status == read_status)

    total = query.count()
    rows = (
        query.order_by(Paper.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        'items': [to_out(x) for x in rows],
        'page': page,
        'page_size': page_size,
        'total': total,
        'total_pages': (total + page_size - 1) // page_size,
    }


@router.post('/upload', response_model=PaperOut)
async def upload_paper(
    file: UploadFile = File(...),
    title: str | None = None,
    authors: str | None = None,
    tags: str | None = None,
    db: Session = Depends(get_db),
):
    path, size, file_hash = await save_upload_file(file)

    exists = db.query(Paper).filter(Paper.file_hash == file_hash).first()
    if exists:
        try:
            os.remove(path)
        except OSError:
            pass
        return to_out(exists)

    tag_names = [x.strip() for x in (tags or '').split(',') if x.strip()]
    item = Paper(
        title=title or (file.filename or 'Untitled Paper'),
        authors=authors,
        tags_text=','.join(tag_names) if tag_names else None,
        filename=file.filename,
        file_path=path,
        file_size=size,
        file_hash=file_hash,
    )
    item.tags_rel = get_or_create_tags(db, tag_names)
    db.add(item)
    db.commit()
    db.refresh(item)
    log_activity(db, action='upload', paper_id=str(item.id), detail=item.title)
    return to_out(item)


@router.post('/upload/batch', response_model=list[PaperOut])
async def upload_papers_batch(
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    out: list[PaperOut] = []
    for f in files:
        try:
            path, size, file_hash = await save_upload_file(f)
        except HTTPException:
            continue

        exists = db.query(Paper).filter(Paper.file_hash == file_hash).first()
        if exists:
            try:
                os.remove(path)
            except OSError:
                pass
            out.append(to_out(exists))
            continue

        item = Paper(
            title=f.filename or 'Untitled Paper',
            filename=f.filename,
            file_path=path,
            file_size=size,
            file_hash=file_hash,
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        log_activity(db, action='upload', paper_id=str(item.id), detail=f'batch:{item.title}')
        out.append(to_out(item))
    return out


@router.post('/fetch', response_model=PaperOut)
async def fetch_paper(payload: PaperFetchRequest, db: Session = Depends(get_db)):
    path, size, file_hash, source_domain = await download_pdf_from_url(str(payload.url))

    exists = db.query(Paper).filter(Paper.file_hash == file_hash).first()
    if exists:
        try:
            os.remove(path)
        except OSError:
            pass
        return to_out(exists)

    parsed = urlparse(str(payload.url))
    filename = os.path.basename(parsed.path) or f'{file_hash[:8]}.pdf'

    tag_names = [x.strip() for x in payload.tags if x and x.strip()]
    item = Paper(
        title=payload.title or filename,
        tags_text=','.join(tag_names) if tag_names else None,
        filename=filename,
        file_path=path,
        file_size=size,
        file_hash=file_hash,
        source_url=str(payload.url),
        source_domain=source_domain,
    )
    item.tags_rel = get_or_create_tags(db, tag_names)
    db.add(item)
    db.commit()
    db.refresh(item)
    log_activity(db, action='fetch', paper_id=str(item.id), detail=item.source_url)
    return to_out(item)


@router.get('/{paper_id}', response_model=PaperOut)
def get_paper(paper_id: UUID, db: Session = Depends(get_db)):
    item = db.query(Paper).filter(Paper.id == paper_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='Paper not found')
    return to_out(item)


@router.put('/{paper_id}', response_model=PaperOut)
def update_paper(paper_id: UUID, payload: PaperUpdate, db: Session = Depends(get_db)):
    item = db.query(Paper).filter(Paper.id == paper_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='Paper not found')

    data = payload.model_dump(exclude_unset=True)
    if 'authors' in data:
        data['authors'] = list_to_str(data['authors'])
    tags_new = None
    if 'tags' in data:
        tags_new = data.pop('tags')

    for k, v in data.items():
        setattr(item, k, v)

    if tags_new is not None:
        clean = [x.strip() for x in tags_new if x and x.strip()]
        item.tags_text = ','.join(clean) if clean else None
        item.tags_rel = get_or_create_tags(db, clean)

    db.commit()
    db.refresh(item)
    log_activity(db, action='update', paper_id=str(item.id), detail='paper updated')
    return to_out(item)


@router.delete('/{paper_id}')
def delete_paper(paper_id: UUID, db: Session = Depends(get_db)):
    item = db.query(Paper).filter(Paper.id == paper_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='Paper not found')

    path = item.file_path
    pid = str(item.id)
    title = item.title
    db.delete(item)
    db.commit()

    log_activity(db, action='delete', paper_id=pid, detail=title)

    if path and os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass

    return {'ok': True}


@router.get('/{paper_id}/download')
def download_paper(paper_id: UUID, db: Session = Depends(get_db)):
    item = db.query(Paper).filter(Paper.id == paper_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='Paper not found')
    if not os.path.exists(item.file_path):
        raise HTTPException(status_code=404, detail='File not found on disk')

    filename = item.filename or f'{paper_id}.pdf'
    return FileResponse(item.file_path, filename=filename, media_type='application/pdf')
