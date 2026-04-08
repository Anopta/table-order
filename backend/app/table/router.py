from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.dependencies import TokenPayload, require_role, verify_store_access
from app.database import get_db_session
from app.table.repository import (
    OrderHistoryRepository,
    TableRepository,
    TableSessionRepository,
)
from app.table.schemas import (
    OrderHistoryResponse,
    TableCreate,
    TableResponse,
    TableUpdate,
    TableWithSessionResponse,
)
from app.table.service import TableService

router = APIRouter(prefix="/api/stores/{store_id}/tables", tags=["Table"])


async def _get_table_service(
    session: AsyncSession = Depends(get_db_session),
) -> TableService:
    return TableService(
        table_repo=TableRepository(session),
        session_repo=TableSessionRepository(session),
        history_repo=OrderHistoryRepository(session),
        db_session=session,
    )


@router.get(
    "",
    response_model=list[TableWithSessionResponse],
    summary="List all tables with session info",
)
async def list_tables(
    store_id: int,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: TableService = Depends(_get_table_service),
):
    tables = await service.list_tables(store_id)
    return [
        TableWithSessionResponse(
            **TableResponse.model_validate(t["table"]).model_dump(),
            active_session_id=t["active_session_id"],
            session_started_at=t["session_started_at"],
            session_total_amount=t["session_total_amount"],
        )
        for t in tables
    ]


@router.post("", response_model=TableResponse, status_code=201, summary="Create table")
async def create_table(
    store_id: int,
    body: TableCreate,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: TableService = Depends(_get_table_service),
):
    table = await service.create_table(store_id, body)
    return TableResponse.model_validate(table)


@router.get("/{table_id}", response_model=TableResponse, summary="Get table details")
async def get_table(
    store_id: int,
    table_id: int,
    _user: TokenPayload = Depends(require_role(["admin", "tablet"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: TableService = Depends(_get_table_service),
):
    table = await service.get_table(store_id, table_id)
    return TableResponse.model_validate(table)


@router.put("/{table_id}", response_model=TableResponse, summary="Update table")
async def update_table(
    store_id: int,
    table_id: int,
    body: TableUpdate,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: TableService = Depends(_get_table_service),
):
    table = await service.update_table(store_id, table_id, body)
    return TableResponse.model_validate(table)


@router.delete("/{table_id}", status_code=204, summary="Delete table")
async def delete_table(
    store_id: int,
    table_id: int,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: TableService = Depends(_get_table_service),
):
    await service.delete_table(store_id, table_id)


@router.post(
    "/{table_id}/complete-session",
    status_code=200,
    summary="Complete table session (service complete)",
)
async def complete_session(
    store_id: int,
    table_id: int,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: TableService = Depends(_get_table_service),
):
    await service.complete_session(store_id, table_id)
    return {"message": "Session completed successfully"}


@router.get(
    "/{table_id}/history",
    summary="Get past order history for table",
)
async def get_table_history(
    store_id: int,
    table_id: int,
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    cursor: int | None = Query(None, ge=1),
    limit: int = Query(20, ge=1, le=100),
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: TableService = Depends(_get_table_service),
):
    result = await service.get_table_history(
        store_id, table_id, date_from, date_to, cursor, limit
    )
    return {
        "items": [OrderHistoryResponse.model_validate(h) for h in result["items"]],
        "next_cursor": result["next_cursor"],
    }
