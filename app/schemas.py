from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rubrics: List[str]
    text: str
    created_date: datetime


class SearchResponse(BaseModel):
    results: List[DocumentOut]
    total: int


class DeleteResponse(BaseModel):
    message: str