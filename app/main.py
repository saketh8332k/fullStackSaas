# app/main.py

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, SessionLocal
from app.models import Base, User, Document, Chunk
from app.schemas import UserSchema, DocumentSchema, AskSchema
from app.auth import hash_password, verify_password, create_access_token
from app.utils import get_db, get_current_user
import random

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Signup
@app.post("/signup")
def signup(user: UserSchema, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    hashed = hash_password(user.password)
    db_user = User(username=user.username, password_hash=hashed)
    db.add(db_user)
    db.commit()
    return {"message": "User created"}

# Login
@app.post("/login")
def login(user: UserSchema, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if not db_user or not verify_password(user.password, db_user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(data={"sub": str(db_user.user_id)})
    return {"token": token}

# Upload
@app.post("/upload")
def upload(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    content = file.file.read()
    filename = file.filename
    doc = Document(user_id=user.user_id, filename=filename, status="Active", risk_score=random.choice(["Low", "Medium", "High"]))
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Mock parsing
    chunks_data = [
        {
            "chunk_id": 1,
            "text_chunk": "Termination clause: Either party may terminate with 90 days’ notice.",
            "embedding": [0.12, -0.45, 0.91, 0.33],
            "metadata": {"page": 1, "contract_name": filename}
        },
        {
            "chunk_id": 2,
            "text_chunk": "Liability cap: Limited to 12 months’ fees.",
            "embedding": [0.01, 0.22, -0.87, 0.44],
            "metadata": {"page": 2, "contract_name": filename}
        }
    ]

    for c in chunks_data:
        chunk = Chunk(
            doc_id=doc.doc_id,
            user_id=user.user_id,
            text_chunk=c["text_chunk"],
            embedding=c["embedding"],
            metadata=c["metadata"]
        )
        db.add(chunk)
    db.commit()

    return {"message": "File uploaded and parsed"}

# List documents
@app.get("/contracts")
def get_contracts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    docs = db.query(Document).filter(Document.user_id == user.user_id).all()
    return docs

# Contract details
@app.get("/contracts/{doc_id}")
def get_contract_detail(doc_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.doc_id == doc_id, Document.user_id == user.user_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    chunks = db.query(Chunk).filter(Chunk.doc_id == doc_id, Chunk.user_id == user.user_id).all()
    return {
        "filename": doc.filename,
        "uploaded_on": str(doc.uploaded_on),
        "expiry_date": doc.expiry_date,
        "status": doc.status,
        "risk_score": doc.risk_score,
        "chunks": [{
            "chunk_id": c.chunk_id,
            "text_chunk": c.text_chunk,
            "embedding": c.embedding,
            "metadata": c.metadata
        } for c in chunks]
    }

# Ask endpoint
@app.post("/ask")
def ask(query: AskSchema, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    chunks = db.query(Chunk).filter(Chunk.user_id == user.user_id).limit(2).all()
    return {
        "answer": "This is a mock answer to your query.",
        "chunks": [{
            "chunk_id": c.chunk_id,
            "text_chunk": c.text_chunk,
            "metadata": c.metadata,
            "relevance": round(random.uniform(0.7, 1.0), 2)
        } for c in chunks]
    }
