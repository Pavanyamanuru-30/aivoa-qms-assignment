from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"

    UserID = Column(Integer, primary_key=True, index=True)
    Name = Column(String, index=True)
    Role = Column(String, default="Complaint Officer")
    Email = Column(String, unique=True, index=True)
    Password = Column(String)

class Complaint(Base):
    __tablename__ = "complaints"

    ComplaintID = Column(Integer, primary_key=True, index=True)
    CustomerName = Column(String, index=True)
    ProductName = Column(String, index=True)
    BatchNo = Column(String, index=True)
    ManufactureDate = Column(String, nullable=True)
    ExpiryDate = Column(String, nullable=True)
    ComplaintType = Column(String)
    Description = Column(Text)
    Severity = Column(String, nullable=True)
    Priority = Column(String, nullable=True)
    Status = Column(String, default="Open")
    Summary = Column(Text, nullable=True)
    RootCause = Column(Text, nullable=True)
    CreatedAt = Column(DateTime(timezone=True), server_default=func.now())

class AILog(Base):
    __tablename__ = "ai_logs"

    LogID = Column(Integer, primary_key=True, index=True)
    Prompt = Column(Text)
    Response = Column(Text)
    Timestamp = Column(DateTime(timezone=True), server_default=func.now())
