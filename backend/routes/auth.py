import os
import uuid
from fastapi import APIRouter, HTTPException, Depends, status, UploadFile, File
from pydantic import BaseModel, EmailStr, Field
from database import db_query
from security import get_password_hash, verify_password, create_access_token, get_current_user_id

router = APIRouter(prefix="/auth", tags=["auth"])

UPLOAD_DIR = os.path.join("uploads", "avatars")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_AVATAR_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
MAX_AVATAR_SIZE = 5 * 1024 * 1024  # 5MB

class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    username_or_email: str = Field(..., min_length=3)
    password: str = Field(...)

class UserUpdate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

class PasswordChange(BaseModel):
    current_password: str = Field(...)
    new_password: str = Field(..., min_length=6)

@router.post("/register")
def register(user_data: UserRegister):
    # Check if username or email exists
    existing = db_query(
        "SELECT id FROM users WHERE username = %s OR email = %s",
        (user_data.username, user_data.email),
        fetchone=True
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or Email already registered"
        )

    # Hash password and insert user
    hashed = get_password_hash(user_data.password)
    user_id = db_query(
        "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
        (user_data.username, user_data.email, hashed),
        commit=True
    )

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User registration failed"
        )

    # Generate token
    token = create_access_token({"user_id": user_id, "username": user_data.username})

    return {
        "message": "User registered successfully",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "username": user_data.username,
            "email": user_data.email,
            "avatar_url": None
        }
    }

@router.post("/login")
def login(login_data: UserLogin):
    # Find user by username or email
    user = db_query(
        "SELECT id, username, email, password_hash, avatar_url FROM users WHERE username = %s OR email = %s",
        (login_data.username_or_email, login_data.username_or_email),
        fetchone=True
    )

    if not user or not verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username/email or password"
        )

    # Create token
    token = create_access_token({"user_id": user["id"], "username": user["username"]})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "avatar_url": user["avatar_url"]
        }
    }

@router.get("/user")
def get_user_profile(user_id: int = Depends(get_current_user_id)):
    user = db_query(
        "SELECT id, username, email, avatar_url, created_at FROM users WHERE id = %s",
        (user_id,),
        fetchone=True
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.put("/user")
def update_user_profile(user_data: UserUpdate, user_id: int = Depends(get_current_user_id)):
    # Check username/email isn't taken by another user
    existing = db_query(
        "SELECT id FROM users WHERE (username = %s OR email = %s) AND id != %s",
        (user_data.username, user_data.email, user_id),
        fetchone=True
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or Email already taken"
        )

    db_query(
        "UPDATE users SET username = %s, email = %s WHERE id = %s",
        (user_data.username, user_data.email, user_id),
        commit=True
    )

    user = db_query("SELECT id, username, email, avatar_url FROM users WHERE id = %s", (user_id,), fetchone=True)
    return user

@router.post("/avatar")
def upload_avatar(file: UploadFile = File(...), user_id: int = Depends(get_current_user_id)):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_AVATAR_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Use PNG, JPG, GIF, or WEBP."
        )

    contents = file.file.read()
    if len(contents) > MAX_AVATAR_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File too large. Maximum size is 5MB."
        )

    # Remove previous avatar file if one exists
    existing = db_query("SELECT avatar_url FROM users WHERE id = %s", (user_id,), fetchone=True)
    if existing and existing["avatar_url"]:
        old_path = existing["avatar_url"].lstrip("/")
        if old_path.startswith("uploads") and os.path.exists(old_path):
            os.remove(old_path)

    filename = f"user_{user_id}_{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(contents)

    avatar_url = f"/uploads/avatars/{filename}"
    db_query("UPDATE users SET avatar_url = %s WHERE id = %s", (avatar_url, user_id), commit=True)

    return {"avatar_url": avatar_url}

@router.put("/password")
def change_password(payload: PasswordChange, user_id: int = Depends(get_current_user_id)):
    user = db_query("SELECT password_hash FROM users WHERE id = %s", (user_id,), fetchone=True)
    if not user or not verify_password(payload.current_password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect"
        )

    new_hash = get_password_hash(payload.new_password)
    db_query(
        "UPDATE users SET password_hash = %s WHERE id = %s",
        (new_hash, user_id),
        commit=True
    )
    return {"message": "Password updated successfully"}

@router.delete("/user")
def delete_account(user_id: int = Depends(get_current_user_id)):
    # Remove avatar file from disk if one exists
    existing = db_query("SELECT avatar_url FROM users WHERE id = %s", (user_id,), fetchone=True)
    if existing and existing["avatar_url"]:
        avatar_path = existing["avatar_url"].lstrip("/")
        if avatar_path.startswith("uploads") and os.path.exists(avatar_path):
            os.remove(avatar_path)

    # Deleting the user cascades to accounts, liabilities, and transactions
    db_query("DELETE FROM users WHERE id = %s", (user_id,), commit=True)
    return {"message": "Account deleted successfully"}
