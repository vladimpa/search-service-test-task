from sqlalchemy import Column, Integer, Text, DateTime
from sqlalchemy.dialects.postgresql import JSON

from app.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=False)
    rubrics = Column(JSON, nullable=False)
    text = Column(Text, nullable=False)
    created_date = Column(DateTime(timezone=False), nullable=False)