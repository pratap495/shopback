from fastapi import APIRouter
from pydantic import BaseModel
import uuid
from rabbitmq.publisher import publish_event
from .database import AuthDatabase
import jwt
import datetime
import os

router = APIRouter()

SECRET_KEY = os.getenv("SECRET_KEY", "your_secret_key")

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    email: str
    otp: str
    new_password: str

class CheckEmailRequest(BaseModel):
    email: str

@router.post("/register")
def register(payload: RegisterRequest):
    request_id = str(uuid.uuid4())

    publish_event(
        event_type="USER_REGISTER",
        data={
            "requestId": request_id,
            "username": payload.username,
            "email": payload.email,
            "password": payload.password
        }
    )

    return {
        "requestId": request_id,
        "status": "PROCESSING",
        "message": "Registration request queued"
    }

@router.post("/login")
def login(payload: LoginRequest):
    """Synchronously logs in the user and returns a JWT token."""
    db = AuthDatabase()
    result = db.verify_user(email=payload.email, password=payload.password)
    
    if result.get('status') == 'SUCCESS':
        token = jwt.encode({
            'email': payload.email,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, SECRET_KEY, algorithm="HS256")
        
        # If jwt.encode returns bytes (older versions), decode to string
        if isinstance(token, bytes):
            token = token.decode('utf-8')
            
        return {
            "status": "SUCCESS",
            "token": token,
            "email": payload.email,
            "message": "Login successful"
        }
    
    return {
        "status": "FAILED",
        "message": result.get("message", "Invalid credentials")
    }

@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest):
    request_id = str(uuid.uuid4())

    publish_event(
        event_type="FORGOT_PASSWORD",
        data={
            "requestId": request_id,
            "email": payload.email
        }
    )

    return {
        "requestId": request_id,
        "status": "PROCESSING",
        "message": "OTP request queued"
    }

@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest):
    request_id = str(uuid.uuid4())

    publish_event(
        event_type="RESET_PASSWORD",
        data={
            "requestId": request_id,
            "email": payload.email,
            "otp": payload.otp,
            "new_password": payload.new_password
        }
    )

    return {
        "requestId": request_id,
        "status": "PROCESSING",
        "message": "Password reset request queued"
    }

@router.post("/check-email")
def check_email(payload: CheckEmailRequest):
    """Synchronously checks if an email is already registered."""
    db = AuthDatabase()
    exists = db.check_email_exists(payload.email)
    return {
        "exists": exists,
        "message": "Email is already registered" if exists else "Email is available"
    }