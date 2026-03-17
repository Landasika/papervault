from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl, field_validator


class PaperBase(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    authors: list[str] = []
    abstract: str | None = None
    publication_date: date | None = None
    venue: str | None = None
    tags: list[str] = []
    category: str | None = None
    doi: str | None = None
    arxiv_id: str | None = None
    notes: str | None = None
    favorite: bool = False
    read_status: str = 'unread'

    @field_validator('read_status')
    @classmethod
    def validate_read_status(cls, v: str) -> str:
        allowed = {'unread', 'reading', 'read'}
        if v not in allowed:
            raise ValueError(f'read_status must be one of {allowed}')
        return v


class PaperCreate(PaperBase):
    pass


class PaperUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=500)
    authors: list[str] | None = None
    abstract: str | None = None
    publication_date: date | None = None
    venue: str | None = None
    tags: list[str] | None = None
    category: str | None = None
    doi: str | None = None
    arxiv_id: str | None = None
    notes: str | None = None
    favorite: bool | None = None
    read_status: str | None = None

    @field_validator('read_status')
    @classmethod
    def validate_read_status(cls, v: str | None) -> str | None:
        if v is None:
            return v
        allowed = {'unread', 'reading', 'read'}
        if v not in allowed:
            raise ValueError(f'read_status must be one of {allowed}')
        return v


class PaperOut(BaseModel):
    id: UUID
    title: str
    authors: list[str] = []
    abstract: str | None = None
    publication_date: date | None = None
    venue: str | None = None
    filename: str | None = None
    file_path: str
    file_size: int | None = None
    file_hash: str | None = None
    source_url: str | None = None
    source_domain: str | None = None
    doi: str | None = None
    arxiv_id: str | None = None
    tags: list[str] = []
    category: str | None = None
    notes: str | None = None
    favorite: bool
    read_status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PaperFetchRequest(BaseModel):
    url: HttpUrl
    title: str | None = None
    tags: list[str] = []


class PaperListResponse(BaseModel):
    items: list[PaperOut]
    page: int
    page_size: int
    total: int
    total_pages: int
