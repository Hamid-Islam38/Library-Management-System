
from sqlalchemy import Column, String, Integer
from database import Base


class Book(Base):
    __tablename__ = "books"

    isbn = Column(String(30), primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    category = Column(String(100), nullable=False)
    count = Column(Integer, default=0, nullable=False)
