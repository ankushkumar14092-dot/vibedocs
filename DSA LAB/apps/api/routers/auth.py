"""Auth routes — M1."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from aiguard_application.auth import LoginUseCase
from api.deps import CurrentUser, get_current_user, get_login_use_case
from api.schemas_auth import LoginRequest, LoginResponse, MeResponse

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
async def login(
    body: LoginRequest,
    request: Request,
    use_case: Annotated[LoginUseCase, Depends(get_login_use_case)],
) -> LoginResponse:
    ip = request.client.host if request.client else None
    result = await use_case.execute(body.email, body.password, ip=ip)
    return LoginResponse(
        access_token=result.access_token,
        token_type=result.token_type,
        roles=list(result.user.role_codes),
    )


@router.get("/me", response_model=MeResponse)
async def me(current: Annotated[CurrentUser, Depends(get_current_user)]) -> MeResponse:
    u = current.user
    return MeResponse(
        id=u.id,
        tenant_id=u.tenant_id,
        email=u.email,
        full_name=u.full_name,
        status=u.status,
        roles=sorted(u.role_codes),
        permissions=sorted(u.permission_codes),
        last_login_at=u.last_login_at,
    )
