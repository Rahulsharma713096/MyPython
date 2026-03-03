from sqlalchemy.orm import Session
import models

def create_record(db: Session, num1: int, num2: int):
    total = num1 + num2
    record = models.Record(num1=num1, num2=num2, total=total)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def get_records(db: Session):
    return db.query(models.Record).all()

def update_record(db: Session, record_id: int, num1: int, num2: int):
    record = db.query(models.Record).filter(models.Record.id == record_id).first()
    if record:
        record.num1 = num1
        record.num2 = num2
        record.total = num1 + num2
        db.commit()
        return record
    return None

def delete_record(db: Session, record_id: int):
    record = db.query(models.Record).filter(models.Record.id == record_id).first()
    if record:
        db.delete(record)
        db.commit()
        return True
    return False