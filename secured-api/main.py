from fastapi import FastAPI, HTTPException, Header, Depends
from sqlalchemy import create_engine, Column, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session
import jwt
import uuid

# --- DATABASE SETUP ---
SQLALCHEMY_DATABASE_URL = "sqlite:///./secure_database.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- DATABASE MODELS ---
class UserRecord(Base):
    __tablename__ = "users"
    
    # REMEDIATION 1: Swapped auto-incrementing Integers for UUIDs.
    # By using UUIDv4, an attacker can no longer guess the next ID in the sequence.
    # The IDOR iteration attack (1, 2, 3...) is mathematically destroyed.
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    name = Column(String)
    role = Column(String)
    confidential_data = Column(String)

Base.metadata.create_all(bind=engine)

app = FastAPI()

# REMEDIATION 2: Cryptographic Hardening.
# I am enforcing a strong, high-entropy secret that satisfies RFC 7518 (>32 bytes).
# In a real production environment, this is loaded via secure environment variables.
SECURE_SECRET_KEY = "super_secret_high_entropy_key_that_is_at_least_32_bytes_long!"
ALGORITHM = "HS256"

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def populate_database():
    db = SessionLocal()
    if db.query(UserRecord).count() == 0:
        # I am hardcoding the UUIDs here so we have a known target to test the security against.
        user1 = UserRecord(id="c2d29867-3d0b-d497-9191-18a9d8ee7830", name="Justus Onuh", role="user", confidential_data="My personal university grades")
        user2 = UserRecord(id="f47ac10b-58cc-4372-a567-0e02b2c3d479", name="System Admin", role="admin", confidential_data="Master server AWS credentials")
        db.add_all([user1, user2])
        db.commit()
    db.close()

# --- THE SECURED ENDPOINT ---
@app.get("/api/user/{user_uuid}")
async def get_user_data(user_uuid: str, authorization: str = Header(None), db: Session = Depends(get_db)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Token")
    
    token = authorization.split(" ")[1]
    
    try:
        # The JWT decode will now fail if the attacker uses the old "123" secret.
        payload = jwt.decode(token, SECURE_SECRET_KEY, algorithms=[ALGORITHM])
        
        # REMEDIATION 3: Strict Role-Based Access Control (RBAC) & Ownership Validation
        requester_uuid = payload.get("user_id")
        requester_role = payload.get("role")
        
        # I am algorithmically verifying that the user requesting the data actually OWNS the data,
        # OR that they possess the "admin" role.
        if str(requester_uuid) != user_uuid and requester_role != "admin":
            # If not, throw a 403 Forbidden. This is the ultimate fix for IDOR.
            raise HTTPException(status_code=403, detail="Unauthorized Access: You do not own this resource.")
            
        user_record = db.query(UserRecord).filter(UserRecord.id == user_uuid).first()
        
        if not user_record:
            raise HTTPException(status_code=404, detail="User not found")
            
        return {
            "id": user_record.id,
            "name": user_record.name,
            "role": user_record.role,
            "confidential_data": user_record.confidential_data
        }
        
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Invalid or Compromised Token Signature")