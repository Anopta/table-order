from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Store


class StoreRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, store_id: int) -> Store | None:
        result = await self._session.execute(
            select(Store).where(Store.id == store_id)
        )
        return result.scalar_one_or_none()
