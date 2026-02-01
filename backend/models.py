# backend/models.py
from sqlalchemy import Column, Integer, String, Boolean, VARCHAR, TIMESTAMP
from database import Base

class Tasks(Base):
    __tablename__ = "tasks"

    task_id = Column(Integer, primary_key=True, index=True)
    task = Column(VARCHAR)
    task_limit = Column(TIMESTAMP(timezone=False))
    complete_date = Column(TIMESTAMP(timezone=False), nullable=True)
    create_date = Column(TIMESTAMP(timezone=False))