from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.repository import AuthRepository
from app.auth.schemas import (
    AdminLoginRequest,
    TableLoginRequest,
    TokenResponse,
    TokenVerifyResponse,
)
from app.auth.service import AuthService
from app.common.dependencies import TokenPayload, get_current_user
from app.database import get_db_session

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


async def _get_auth_repo(
    session: AsyncSession = Depends(get_db_session),
) -> AuthRepository:
    return AuthRepository(session)


async def _get_auth_service(
    repo: AuthRepository = Depends(_get_auth_repo),
) -> AuthService:
    return AuthService(repo)


@router.post(
    "/admin/login",
    response_model=TokenResponse,
    summary="Admin login",
    description="Authenticate a store admin and return a JWT token (16-hour expiry).",
)
async def admin_login(
    body: AdminLoginRequest,
    service: AuthService = Depends(_get_auth_service),
) -> TokenResponse:
    return await service.authenticate_admin(body)


@router.post(
    "/table/login",
    response_model=TokenResponse,
    summary="Table tablet login",
    description="Authenticate a table tablet and return a JWT token (16-hour expiry).",
)
async def table_login(
    body: TableLoginRequest,
    service: AuthService = Depends(_get_auth_service),
) -> TokenResponse:
    return await service.authenticate_table(body)


@router.post(
    "/token/verify",
    response_model=TokenVerifyResponse,
    summary="Verify token",
    description="Verify the validity of a JWT token and return its claims.",
)
async def verify_token(
    user: TokenPayload = Depends(get_current_user),
) -> TokenVerifyResponse:
    return TokenVerifyResponse(
        valid=True,
        role=user.role,
        store_id=user.store_id,
    )


@router.post(
    "/logout",
    summary="Logout",
    description="Logout the current user. Client should discard the token.",
)
async def logout(
    user: TokenPayload = Depends(get_current_user),
) -> dict[str, str]:
    return {"message": "Logged out successfully"}
