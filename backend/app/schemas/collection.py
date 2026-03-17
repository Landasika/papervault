from pydantic import BaseModel


class CollectionBase(BaseModel):
    name: str
    description: str | None = None
    paper_ids: list[str] = []


class CollectionCreate(CollectionBase):
    pass


class CollectionUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    paper_ids: list[str] | None = None


class CollectionOut(CollectionBase):
    id: int

    class Config:
        from_attributes = True
