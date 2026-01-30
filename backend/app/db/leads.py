from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, ForeignKey, func
from backend.app.db.base import Base

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True)

    name = Column(String(255))
    email = Column(String(255), index=True)
    company = Column(String(255))
    domain = Column(String(255))
    role = Column(String(255))


    created_at = Column(DateTime(timezone=True), server_default=func.now())
