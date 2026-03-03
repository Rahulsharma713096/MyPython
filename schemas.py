from pydantic import BaseModel

class RecordCreate(BaseModel):
    num1: int
    num2: int

class RecordResponse(BaseModel):
    id: int
    num1: int
    num2: int
    total: int

    class Config:
        orm_mode = True