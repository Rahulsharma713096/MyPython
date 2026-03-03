import crud
import models


def clear_db(db):
    db.query(models.Record).delete()
    db.commit()


def test_create_record(db):
    clear_db(db)
    rec = crud.create_record(db, 2, 3)
    assert rec is not None
    assert rec.num1 == 2
    assert rec.num2 == 3
    assert rec.total == 5


def test_get_records(db):
    clear_db(db)
    crud.create_record(db, 1, 1)
    crud.create_record(db, 4, 6)
    records = crud.get_records(db)
    assert isinstance(records, list)
    assert len(records) == 2


def test_update_and_delete(db):
    clear_db(db)
    rec = crud.create_record(db, 5, 5)
    updated = crud.update_record(db, rec.id, 7, 8)
    assert updated is not None
    assert updated.total == 15

    # delete
    success = crud.delete_record(db, rec.id)
    assert success is True
    # ensure it's gone
    records = crud.get_records(db)
    assert all(r.id != rec.id for r in records)
