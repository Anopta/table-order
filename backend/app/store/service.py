from app.common.exceptions import NotFoundError
from app.store.repository import StoreRepository


class StoreService:
    def __init__(self, repo: StoreRepository):
        self._repo = repo

    async def get_store(self, store_id: int):
        store = await self._repo.get_by_id(store_id)
        if not store:
            raise NotFoundError("Store not found")
        return store
