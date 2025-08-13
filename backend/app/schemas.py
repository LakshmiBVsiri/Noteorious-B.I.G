from pydantic import BaseModel, Field
from typing import List

class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)

class NoteOut(BaseModel):
    id: int
    title: str
    content: str
    tags: list[str] = []
    created_at: str

class SummarizeOut(BaseModel):
    summary: str

class TagOut(BaseModel):
    tags: list[str]

class SearchHit(BaseModel):
    id: int
    title: str
    snippet: str
    score: float
    tags: list[str] = []
