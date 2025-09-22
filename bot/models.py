from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, func

Base = declarative_base()

class Site(Base):
    __tablename__ = "sites"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    url = Column(String, nullable=False)
    interval_seconds = Column(Integer, default=60)
    is_active = Column(Boolean, default=True)
    last_checked_at = Column(DateTime(timezone=True))
    last_status_code = Column(Integer, nullable=True)
    checks = relationship("Check", back_populates="site", cascade="all, delete-orphan")

class Check(Base):
    __tablename__ = "checks"
    id = Column(Integer, primary_key=True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False, index=True)
    status_code = Column(Integer, nullable=True)
    response_time_ms = Column(Float, nullable=True)
    checked_at = Column(DateTime(timezone=True), server_default=func.now())
    site = relationship("Site", back_populates="checks")
