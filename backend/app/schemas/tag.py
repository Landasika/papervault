from pydantic import BaseModel


class TagBase(BaseModel):
    name: str
    slug: str
    description: str | None = None
    color: str = '#3B82F6'
    parent_id: int | None = None


class TagCreate(TagBase):
    pass


class TagUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None
    description: str | None = None
    color: str | None = None
    parent_id: int | None = None


class TagOut(TagBase):
    id: int

    class Config:
        from_attributes = True
