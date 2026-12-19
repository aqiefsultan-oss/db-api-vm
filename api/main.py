import os
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

load_dotenv()

DB_USER = os.getenv("DB_USER", "user_app")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "kampus_db")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String(100), nullable=False)
    keterangan = Column(String(255), nullable=True)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DB API VM")

class ItemIn(BaseModel):
    nama: str
    keterangan: str | None = None

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/items")
def list_items(db: Session = Depends(get_db)):
    return db.query(Item).all()

@app.post("/items", status_code=201)
def create_item(payload: ItemIn, db: Session = Depends(get_db)):
    item = Item(nama=payload.nama, keterangan=payload.keterangan)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@app.put("/items/{item_id}")
def update_item(item_id: int, payload: ItemIn, db: Session = Depends(get_db)):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    item.nama = payload.nama
    item.keterangan = payload.keterangan
    db.commit()
    db.refresh(item)
    return item

@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    db.delete(item)
    db.commit()
    return {"deleted": item_id}
