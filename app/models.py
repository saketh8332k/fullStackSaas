# app/models.py

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import VECTOR

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)

class Document(Base):
    __tablename__ = "documents"
    doc_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    filename = Column(String, nullable=False)
    uploaded_on = Column(DateTime(timezone=True), server_default=func.now())
    expiry_date = Column(String)
    status = Column(String)
    risk_score = Column(String)

class Chunk(Base):
    __tablename__ = "chunks"
    chunk_id = Column(Integer, primary_key=True, index=True)
    doc_id = Column(Integer, ForeignKey("documents.doc_id"))
    user_id = Column(Integer, ForeignKey("users.user_id"))
    text_chunk = Column(Text)
    embedding = Column(VECTOR(4))
    metadata = Column(JSON)
