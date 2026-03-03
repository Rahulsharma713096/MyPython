from sqlalchemy import Column, Integer
from database import Base

class Record(Base):
    __tablename__ = "records"

    id = Column(Integer, primary_key=True, index=True)
    num1 = Column(Integer)
    num2 = Column(Integer)
    total = Column(Integer)