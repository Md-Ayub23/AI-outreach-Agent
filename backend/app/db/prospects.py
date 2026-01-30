from sqlalchemy import Column, Integer, String, DateTime, func
from backend.app.db.base import Base


class Prospect(Base):
    __tablename__ = "prospects"  # Renamed from "people"

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String(255), nullable=False)
    domain = Column(String(255))
    name = Column(String(255), nullable=False)
    role = Column(String(255))
    email = Column(String(255), unique=True, index=True)
    priority = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 🔥 Outreach Agent fields (NEW)
    outreach_status = Column(String(50), default="pending")
    last_email_sent_at = Column(DateTime(timezone=True))
    reply_status = Column(String(50))
    reply_received_at = Column(DateTime(timezone=True))