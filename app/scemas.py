# app/schemas.py

from pydantic import BaseModel
from typing import List, Optional

class UserSchema(BaseModel):
    username: str
    password: str

class DocumentSchema(BaseModel):
    filename: str
    expiry_date: Optional[str] = None
    status: Optional[str] = None
    risk_score: Optional[str] = None

class ChunkSchema(BaseModel):
    chunk_id: int
    text_chunk: str
    embedding: List[float]
    metadata: dict

class AskSchema(BaseModel):
    query: str
