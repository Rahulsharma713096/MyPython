from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from sqlalchemy.orm import Session
from typing import List

# Helpful runtime check for missing optional dependencies
try:
    # ensure SQLAlchemy is importable (helps surface environment issues early)
    import sqlalchemy  # noqa: F401
except ModuleNotFoundError as e:
    raise RuntimeError(
        "Missing dependency: sqlalchemy.\nMake sure you've installed requirements and activated your virtual environment: `python -m venv .venv; .\\.venv\\Scripts\\Activate.ps1; pip install -r requirements.txt`"
    ) from e

import schemas, crud
import database
import models  # noqa: F401  (import to register models with SQLAlchemy's metadata)

# Create database tables
# `Base` is created dynamically by SQLAlchemy's declarative_base(); static type
# checkers may not know it has a `metadata` attribute. Silence that specific
# message here.
getattr(database.Base, "metadata").create_all(bind=database.engine)

app = FastAPI(title="Professional FastAPI MVC App")

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------- HTML PAGE ----------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# ---------- REST APIs ----------

@app.post("/api/records", response_model=schemas.RecordResponse)
def create(record: schemas.RecordCreate, db: Session = Depends(get_db)):
    return crud.create_record(db, record.num1, record.num2)

@app.get("/api/records", response_model=List[schemas.RecordResponse])
def read(db: Session = Depends(get_db)):
    return crud.get_records(db)

@app.put("/api/records/{record_id}")
def update(record_id: int, record: schemas.RecordCreate, db: Session = Depends(get_db)):
    updated = crud.update_record(db, record_id, record.num1, record.num2)
    if not updated:
        raise HTTPException(status_code=404, detail="Not found")
    return updated

@app.delete("/api/records/{record_id}")
def delete(record_id: int, db: Session = Depends(get_db)):
    success = crud.delete_record(db, record_id)
    if not success:
        raise HTTPException(status_code=404, detail="Not found")
    return {"deleted": True}