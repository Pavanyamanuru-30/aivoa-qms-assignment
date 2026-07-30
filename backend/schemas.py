from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    Email: EmailStr
    Name: str
    Role: Optional[str] = "Complaint Officer"

class UserCreate(UserBase):
    Password: str

class UserResponse(UserBase):
    UserID: int

    class Config:
        from_attributes = True

class ComplaintBase(BaseModel):
    Description: str

class ComplaintCreate(ComplaintBase):
    pass

class ComplaintResponse(BaseModel):
    ComplaintID: int
    CustomerName: Optional[str] = None
    ProductName: Optional[str] = None
    BatchNo: Optional[str] = None
    ManufactureDate: Optional[str] = None
    ExpiryDate: Optional[str] = None
    ComplaintType: Optional[str] = None
    Description: str
    Severity: Optional[str] = None
    Priority: Optional[str] = None
    Status: str
    Summary: Optional[str] = None
    RootCause: Optional[str] = None
    CreatedAt: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
