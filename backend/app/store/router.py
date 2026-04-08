from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.dependencies import TokenPayload, require_role, verify_store_access
from app.database import get_db_session
from app.store.repository import StoreRepository
from app.store.schemas import StoreResponse
from app.store.service import StoreService

router = APIRouter(prefix="/api/stores", tags=["Store"])


async def _get_store_service(
    session: AsyncSession = Depends(get_db_session),
) -> StoreService:
    return StoreService(StoreRepository(session))


@router.get(
    "/{store_id}",
    response_model=StoreResponse,
    summary="Get store details",
    description="Retrieve store information. Admin only.",
)
async def get_store(
    store_id: int,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: StoreService = Depends(_get_store_service),
) -> StoreResponse:
    store = await service.get_store(store_id)
    return StoreResponse.model_validate(store)
