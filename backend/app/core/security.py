"""Security utilities: JWT verification, password hashing, and field encryption."""

import base64
import hashlib
from functools import lru_cache
from typing import Any

import jwt
from cryptography.fernet import Fernet
from jwt import PyJWKClient
from passlib.context import CryptContext

from app.config import get_settings
from app.core.errors import UnauthorizedError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    """Hash a password with bcrypt."""
    return str(pwd_context.hash(plain))


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a plain password against its bcrypt hash."""
    return bool(pwd_context.verify(plain, hashed))


@lru_cache
def _get_fernet() -> Fernet:
    settings = get_settings()
    if settings.field_encryption_key:
        key = settings.field_encryption_key.encode("utf-8")
    else:
        digest = hashlib.sha256(settings.jwt_secret.encode("utf-8")).digest()
        key = base64.urlsafe_b64encode(digest)
    return Fernet(key)


def encrypt_value(value: str) -> str:
    """Encrypt sensitive strings (e.g. integration tokens) at rest."""
    return _get_fernet().encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_value(token: str) -> str:
    """Decrypt sensitive strings stored at rest."""
    return _get_fernet().decrypt(token.encode("utf-8")).decode("utf-8")


@lru_cache
def _get_jwks_client(jwks_url: str) -> PyJWKClient:
    return PyJWKClient(jwks_url)


def decode_access_token(token: str) -> dict[str, Any]:
    """Verify and decode a Supabase or local JWT access token."""
    settings = get_settings()
    try:
        header = jwt.get_unverified_header(token)
        alg = header.get("alg", "HS256")
        if alg.startswith(("RS", "ES")) and settings.supabase_jwks_url:
            signing_key = _get_jwks_client(settings.supabase_jwks_url).get_signing_key_from_jwt(
                token
            )
            return jwt.decode(
                token,
                signing_key.key,
                algorithms=[alg],
                options={"verify_aud": False},
            )
        secret = settings.supabase_jwt_secret or settings.jwt_secret
        return jwt.decode(token, secret, algorithms=["HS256"], options={"verify_aud": False})
    except jwt.PyJWTError as exc:
        raise UnauthorizedError("Invalid or expired session token.") from exc
