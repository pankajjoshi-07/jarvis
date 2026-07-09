"""
Aegis AI Auth Endpoints.
Verifies security configurations when modifying system characteristics.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

router = APIRouter()


class LoginPayload(BaseModel):
    """Pydantic model representing credentials input."""
    passkey: str = Field(..., min_length=4)


class LoginResponse(BaseModel):
    """Pydantic token output payload."""
    authenticated: bool
    token: str


@router.post("/login", response_model=LoginResponse)
async def login_client(payload: LoginPayload):
    """
    Validates configuration authentication credentials and returns login token.
    """
    # Stub validation
    if payload.passkey == "aegis":
        return LoginResponse(authenticated=True, token="aegis_session_token_stub")
    raise HTTPException(status_code=401, detail="Unauthorized access key.")
