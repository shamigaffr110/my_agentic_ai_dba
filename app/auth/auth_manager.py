# =========================================================
# Authentication & Authorization Manager
# Autonomous AI DBA Operations Platform
# =========================================================

import json
import os
import hmac
import hashlib
import base64
from datetime import datetime, timedelta
from typing import Optional

from fastapi import HTTPException, status, Cookie
from pydantic import BaseModel

# =========================================================
# CONFIGURATION
# =========================================================

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "ai-dba-platform-super-secret-key-2026-change-in-prod")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 hours

USERS_FILE = "data/users.json"


# =========================================================
# SIMPLE BCRYPT-FREE PASSWORD HASHING (PBKDF2 HMAC)
# =========================================================

def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000)
    return f"pbkdf2$sha256$100000${salt}${dk.hex()}"


def verify_password(plain_password: str, hashed: str) -> bool:
    try:
        if hashed.startswith("pbkdf2$"):
            _, algo, iterations, salt, stored_hash = hashed.split("$")
            dk = hashlib.pbkdf2_hmac(algo, plain_password.encode(), salt.encode(), int(iterations))
            return hmac.compare_digest(dk.hex(), stored_hash)
        return False
    except Exception:
        return False


# =========================================================
# SIMPLE JWT IMPLEMENTATION (stdlib only)
# =========================================================

def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64url_decode(s: str) -> bytes:
    padding = 4 - len(s) % 4
    if padding < 4:
        s += "=" * padding
    return base64.urlsafe_b64decode(s)


def _jwt_sign(payload: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    h = _b64url_encode(json.dumps(header, separators=(",", ":")).encode())
    p = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode())
    msg = f"{h}.{p}".encode()
    sig = hmac.new(SECRET_KEY.encode(), msg, hashlib.sha256).digest()
    return f"{h}.{p}.{_b64url_encode(sig)}"


def _jwt_verify(token: str) -> Optional[dict]:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        h, p, sig = parts
        msg = f"{h}.{p}".encode()
        expected_sig = hmac.new(SECRET_KEY.encode(), msg, hashlib.sha256).digest()
        actual_sig = _b64url_decode(sig)
        if not hmac.compare_digest(expected_sig, actual_sig):
            return None
        payload = json.loads(_b64url_decode(p))
        # Check expiry
        exp = payload.get("exp", 0)
        if datetime.utcnow().timestamp() > exp:
            return None
        return payload
    except Exception:
        return None


# =========================================================
# MODELS
# =========================================================

class User(BaseModel):
    username: str
    email: str
    full_name: str
    role: str
    disabled: bool = False


class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None


# =========================================================
# ROLE PERMISSIONS
# =========================================================

ROLE_PERMISSIONS = {
    "admin": {
        "can_approve": True, "can_execute": True, "can_manage_users": True,
        "can_export": True, "can_configure": True, "can_monitor": True,
        "can_view_reports": True, "can_nlp_query": True, "can_run_monitoring": True,
    },
    "dba": {
        "can_approve": True, "can_execute": True, "can_manage_users": False,
        "can_export": True, "can_configure": False, "can_monitor": True,
        "can_view_reports": True, "can_nlp_query": True, "can_run_monitoring": True,
    },
    "viewer": {
        "can_approve": False, "can_execute": False, "can_manage_users": False,
        "can_export": True, "can_configure": False, "can_monitor": True,
        "can_view_reports": True, "can_nlp_query": True, "can_run_monitoring": False,
    },
}


# =========================================================
# USER STORE
# =========================================================

def _ensure_users_file():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(USERS_FILE):
        default_users = [
            {
                "username": "admin", "email": "admin@aidba.local",
                "full_name": "System Administrator", "role": "admin",
                "disabled": False, "hashed_password": hash_password("admin123"),
                "created_at": str(datetime.now()),
            },
            {
                "username": "dba", "email": "dba@aidba.local",
                "full_name": "Database Administrator", "role": "dba",
                "disabled": False, "hashed_password": hash_password("dba123"),
                "created_at": str(datetime.now()),
            },
            {
                "username": "viewer", "email": "viewer@aidba.local",
                "full_name": "Read-Only Viewer", "role": "viewer",
                "disabled": False, "hashed_password": hash_password("viewer123"),
                "created_at": str(datetime.now()),
            },
        ]
        with open(USERS_FILE, "w") as f:
            json.dump(default_users, f, indent=2)


def _load_users() -> list:
    _ensure_users_file()
    with open(USERS_FILE, "r") as f:
        return json.load(f)


def _save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


# =========================================================
# AUTH FUNCTIONS
# =========================================================

def get_user(username: str) -> Optional[dict]:
    for user in _load_users():
        if user["username"] == username:
            return user
    return None


def get_all_users() -> list:
    return _load_users()


def authenticate_user(username: str, password: str) -> Optional[dict]:
    user = get_user(username)
    if not user or user.get("disabled"):
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    payload = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    payload["exp"] = int(expire.timestamp())
    return _jwt_sign(payload)


def decode_token(token: str) -> Optional[TokenData]:
    payload = _jwt_verify(token)
    if not payload:
        return None
    username = payload.get("sub")
    role = payload.get("role")
    if not username:
        return None
    return TokenData(username=username, role=role)


def get_current_user_from_cookie(access_token: Optional[str] = Cookie(default=None)) -> Optional[dict]:
    if not access_token:
        return None
    token_data = decode_token(access_token)
    if not token_data:
        return None
    user = get_user(token_data.username)
    if not user or user.get("disabled"):
        return None
    return user


def require_auth(access_token: Optional[str] = Cookie(default=None)) -> dict:
    user = get_current_user_from_cookie(access_token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    return user


# =========================================================
# PERMISSION CHECKS
# =========================================================

def check_permission(user: dict, permission: str) -> bool:
    role = user.get("role", "viewer")
    return ROLE_PERMISSIONS.get(role, ROLE_PERMISSIONS["viewer"]).get(permission, False)


def require_permission(user: dict, permission: str):
    if not check_permission(user, permission):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                           detail=f"Permission denied: {permission} required")


# =========================================================
# USER MANAGEMENT
# =========================================================

def create_user(username: str, password: str, email: str, full_name: str, role: str) -> dict:
    users = _load_users()
    if any(u["username"] == username for u in users):
        raise HTTPException(status_code=400, detail="Username already exists")
    new_user = {
        "username": username, "email": email, "full_name": full_name,
        "role": role, "disabled": False,
        "hashed_password": hash_password(password),
        "created_at": str(datetime.now()),
    }
    users.append(new_user)
    _save_users(users)
    return {k: v for k, v in new_user.items() if k != "hashed_password"}


def update_user_role(username: str, new_role: str) -> bool:
    users = _load_users()
    for user in users:
        if user["username"] == username:
            user["role"] = new_role
            _save_users(users)
            return True
    return False


def disable_user(username: str) -> bool:
    users = _load_users()
    for user in users:
        if user["username"] == username:
            user["disabled"] = True
            _save_users(users)
            return True
    return False
