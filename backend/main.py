from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
import models
import schemas
import database
import auth
import ai_agent
from datetime import timedelta

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="AI Customer Complaint Management System")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For dev only.
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.Email == user.Email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = auth.get_password_hash(user.Password)
    new_user = models.User(Email=user.Email, Name=user.Name, Password=hashed_password, Role=user.Role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.Email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.Password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.Email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/complaints", response_model=schemas.ComplaintResponse)
def create_complaint(complaint: schemas.ComplaintCreate, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Run the AI workflow
    ai_result = ai_agent.process_complaint_text(complaint.Description)
    
    extracted = ai_result.get("extracted_data", {})
    
    new_complaint = models.Complaint(
        Description=complaint.Description,
        CustomerName=extracted.get("CustomerName"),
        ProductName=extracted.get("ProductName"),
        BatchNo=extracted.get("BatchNo"),
        ManufactureDate=extracted.get("ManufactureDate"),
        ExpiryDate=extracted.get("ExpiryDate"),
        ComplaintType=extracted.get("ComplaintType"),
        Severity=ai_result.get("severity", "Medium"),
        Summary=ai_result.get("summary"),
        RootCause=ai_result.get("root_cause"),
        Status="Open"
    )
    db.add(new_complaint)
    db.commit()
    db.refresh(new_complaint)
    return new_complaint

@app.get("/complaints", response_model=list[schemas.ComplaintResponse])
def read_complaints(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    complaints = db.query(models.Complaint).offset(skip).limit(limit).all()
    return complaints

@app.get("/complaints/{complaint_id}", response_model=schemas.ComplaintResponse)
def read_complaint(complaint_id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    complaint = db.query(models.Complaint).filter(models.Complaint.ComplaintID == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint
