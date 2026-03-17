import hashlib
import os
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

import aiohttp
from fastapi import HTTPException, UploadFile

from app.core.config import settings


def ensure_storage_dir() -> Path:
    path = Path(settings.STORAGE_PATH)
    path.mkdir(parents=True, exist_ok=True)
    return path


def list_to_str(items: list[str] | None) -> str | None:
    if items is None:
        return None
    return ','.join([i.strip() for i in items if i and i.strip()])


def str_to_list(value: str | None) -> list[str]:
    if not value:
        return []
    return [x.strip() for x in value.split(',') if x.strip()]


def file_sha256(file_bytes: bytes) -> str:
    return hashlib.sha256(file_bytes).hexdigest()


async def save_upload_file(file: UploadFile) -> tuple[str, int, str]:
    if not file.filename or not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail='Only PDF files are allowed')

    storage_dir = ensure_storage_dir()
    data = await file.read()
    size = len(data)
    file_hash = file_sha256(data)

    ext = os.path.splitext(file.filename)[1] or '.pdf'
    saved_name = f"{uuid4().hex}{ext}"
    path = storage_dir / saved_name
    path.write_bytes(data)
    return str(path), size, file_hash


async def download_pdf_from_url(url: str) -> tuple[str, int, str, str | None]:
    storage_dir = ensure_storage_dir()
    parsed = urlparse(url)
    source_domain = parsed.netloc

    async with aiohttp.ClientSession() as session:
        async with session.get(url, timeout=60) as resp:
            if resp.status != 200:
                raise HTTPException(status_code=400, detail=f'Failed to download file: {resp.status}')
            content_type = (resp.headers.get('Content-Type') or '').lower()
            data = await resp.read()

    if 'pdf' not in content_type and not url.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail='URL does not appear to be a PDF')

    size = len(data)
    file_hash = file_sha256(data)
    saved_name = f"{uuid4().hex}.pdf"
    path = storage_dir / saved_name
    path.write_bytes(data)

    return str(path), size, file_hash, source_domain
