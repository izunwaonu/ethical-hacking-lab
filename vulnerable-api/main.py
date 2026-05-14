from fastapi import FastAPI, HTTPException, Header, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session
import jwt
import os

# --- DATABASE SETUP ---
# I am setting up a real SQLite database file to simulate a production environment.
SQLALCHEMY_DATABASE_URL = "sqlite:///./lab_database.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- DATABASE MODELS ---
class UserRecord(Base):
    __tablename__ = "users"
    
    # THE ROOT CAUSE: I am using an auto-incrementing Integer as the primary key.
    # This means the database assigns IDs sequentially (1, 2, 3...). 
    # An attacker can easily predict and iterate through these numbers.
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    role = Column(String)
    confidential_data = Column(String)

# Create the tables in the database file
Base.metadata.create_all(bind=engine)

app = FastAPI()

SECRET_KEY = "123"  # Intentionally weak for the JWT attack demonstration
ALGORITHM = "HS256"

# Database dependency to handle connections per request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- INITIALIZATION SCRIPT ---
@app.on_event("startup")
def populate_database():
    # When the server starts, I am injecting real records into the database 
    # ONLY if it is empty, giving my attacker tool something real to extract.
    db = SessionLocal()
    if db.query(UserRecord).count() == 0:
        db.add_all([
            UserRecord(name="Justus Onuh", role="user", confidential_data="My personal university grades"),
            UserRecord(name="System Admin", role="admin", confidential_data="Master server AWS credentials"),
            UserRecord(name="Target Victim", role="user", confidential_data="Victim's private API keys")
        ])
        db.commit()
    db.close()

# --- THE VULNERABLE ENDPOINT ---
@app.get("/api/user/{user_id}")
async def get_user_data(user_id: int, authorization: str = Header(None), db: Session = Depends(get_db)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Token")
    
    token = authorization.split(" ")[1]
    
    try:
        # I decode the token to ensure the user is authenticated.
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # CRITICAL VULNERABILITY (IDOR):
        # I am querying the real SQL database using ONLY the user_id from the URL.
        # I am NOT checking if payload["user_id"] == user_id. 
        # The SQL query simply executes: SELECT * FROM users WHERE id = {user_id};
        user_record = db.query(UserRecord).filter(UserRecord.id == user_id).first()
        
        if not user_record:
            raise HTTPException(status_code=404, detail="User not found in database")
            
        return {
            "id": user_record.id,
            "name": user_record.name,
            "role": user_record.role,
            "confidential_data": user_record.confidential_data
        }
        
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Invalid Token Signature")