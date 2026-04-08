import { useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/app/hooks";
import { loadCategories, loadMenuItems } from "./menuSlice";
import CategorySidebar from "./CategorySidebar";
import MenuItemCard from "./MenuItemCard";
import FloatingCartBar from "./FloatingCartBar";
import Loading from "@/components/common/Loading";

export default function MenuPage() {
  const dispatch = useAppDispatch();
  const { items, selectedCategoryId, loading } = useAppSelector((s) => s.menu);
  const storeId = useAppSelector((s) => s.auth.storeId);

  useEffect(() => {
    if (storeId) {
      dispatch(loadCategories(storeId));
      dispatch(loadMenuItems({ storeId }));
    }
  }, [dispatch, storeId]);

  useEffect(() => {
    if (storeId && selectedCategoryId) {
      dispatch(loadMenuItems({ storeId, categoryId: selectedCategoryId }));
    }
  }, [dispatch, storeId, selectedCategoryId]);

  const filteredItems = selectedCategoryId
    ? items.filter((i) => i.category_id === selectedCategoryId)
    : items;

  return (
    <div className="flex h-full relative" data-testid="menu-page">
      <CategorySidebar />
      <div className="flex-1 p-4 overflow-y-auto pb-24">
        {loading ? (
          <Loading />
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {filteredItems.map((item) => (
              <MenuItemCard key={item.id} item={item} />
            ))}
            {filteredItems.length === 0 && (
              <p className="text-gray-400 col-span-full text-center py-10">
                No menu items available
              </p>
            )}
          </div>
        )}
      </div>
      <FloatingCartBar />
    </div>
  );
}
