import { useEffect, useState } from "react";
import { useAppDispatch, useAppSelector } from "@/app/hooks";
import { loadCategories, loadMenuItems } from "@/features/menu/menuSlice";
import * as adminMenuApi from "@/api/adminMenu";
import type { MenuItem } from "@/api/menu";
import ImageUploader from "./ImageUploader";

export default function MenuManagementPage() {
  const dispatch = useAppDispatch();
  const storeId = useAppSelector((s) => s.adminAuth.storeId);
  const { categories, items } = useAppSelector((s) => s.menu);

  const [catName, setCatName] = useState("");
  const [editingItem, setEditingItem] = useState<MenuItem | null>(null);
  const [form, setForm] = useState({
    category_id: 0,
    name: "",
    price: "",
    description: "",
    image_url: "",
  });

  useEffect(() => {
    if (storeId) {
      dispatch(loadCategories(storeId));
      dispatch(loadMenuItems({ storeId }));
    }
  }, [dispatch, storeId]);

  const refresh = () => {
    if (storeId) {
      dispatch(loadCategories(storeId));
      dispatch(loadMenuItems({ storeId }));
    }
  };

  const handleAddCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!storeId || !catName) return;
    await adminMenuApi.createCategory(storeId, {
      name: catName,
      display_order: categories.length,
    });
    setCatName("");
    refresh();
  };

  const handleDeleteCategory = async (catId: number) => {
    if (!storeId) return;
    try {
      await adminMenuApi.deleteCategory(storeId, catId);
      refresh();
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: { message?: string } } } };
      alert(error.response?.data?.error?.message ?? "Failed to delete category");
    }
  };

  const resetForm = () => {
    setEditingItem(null);
    setForm({ category_id: 0, name: "", price: "", description: "", image_url: "" });
  };

  const handleEditItem = (item: MenuItem) => {
    setEditingItem(item);
    setForm({
      category_id: item.category_id,
      name: item.name,
      price: String(item.price),
      description: item.description ?? "",
      image_url: item.image_url ?? "",
    });
  };

  const handleSubmitItem = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!storeId || !form.category_id) return;
    const data = {
      category_id: form.category_id,
      name: form.name,
      price: Number(form.price),
      description: form.description || undefined,
      image_url: form.image_url || undefined,
    };
    if (editingItem) {
      await adminMenuApi.updateMenuItem(storeId, editingItem.id, data);
    } else {
      await adminMenuApi.createMenuItem(storeId, data);
    }
    resetForm();
    refresh();
  };

  const handleDeleteItem = async (itemId: number) => {
    if (!storeId) return;
    await adminMenuApi.deleteMenuItem(storeId, itemId);
    refresh();
  };

  return (
    <div className="p-6 max-w-5xl" data-testid="menu-management-page">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">Menu Management</h1>

      {/* Categories Section */}
      <div className="bg-white rounded-xl p-4 shadow-sm mb-6">
        <h2 className="font-semibold text-gray-700 mb-3">Categories</h2>
        <form onSubmit={handleAddCategory} className="flex gap-2 mb-3">
          <input
            type="text"
            value={catName}
            onChange={(e) => setCatName(e.target.value)}
            placeholder="Category name"
            className="flex-1 px-3 py-2 border rounded-lg"
            required
            data-testid="category-name-input"
          />
          <button type="submit" className="px-4 py-2 bg-indigo-600 text-white rounded-lg min-h-[44px]" data-testid="category-add-button">
            Add
          </button>
        </form>
        <div className="flex flex-wrap gap-2">
          {categories.map((cat) => (
            <div key={cat.id} className="flex items-center gap-1 bg-gray-100 rounded-lg px-3 py-2" data-testid={`category-tag-${cat.id}`}>
              <span className="text-sm">{cat.name}</span>
              <button
                onClick={() => handleDeleteCategory(cat.id)}
                className="text-red-400 hover:text-red-600 ml-1 min-w-[24px] min-h-[24px]"
                data-testid={`category-delete-${cat.id}`}
              >
                x
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Menu Item Form */}
      <div className="bg-white rounded-xl p-4 shadow-sm mb-6">
        <h2 className="font-semibold text-gray-700 mb-3">
          {editingItem ? "Edit Menu Item" : "Add Menu Item"}
        </h2>
        <form onSubmit={handleSubmitItem} className="grid grid-cols-2 gap-3" data-testid="menu-item-form">
          <select
            value={form.category_id}
            onChange={(e) => setForm({ ...form, category_id: Number(e.target.value) })}
            className="px-3 py-2 border rounded-lg"
            required
            data-testid="menu-item-category"
          >
            <option value={0}>Select Category</option>
            {categories.map((cat) => (
              <option key={cat.id} value={cat.id}>{cat.name}</option>
            ))}
          </select>
          <input
            type="text"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            placeholder="Item name"
            className="px-3 py-2 border rounded-lg"
            required
            data-testid="menu-item-name"
          />
          <input
            type="number"
            value={form.price}
            onChange={(e) => setForm({ ...form, price: e.target.value })}
            placeholder="Price"
            className="px-3 py-2 border rounded-lg"
            required
            min={0}
            data-testid="menu-item-price"
          />
          <input
            type="text"
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            placeholder="Description (optional)"
            className="px-3 py-2 border rounded-lg"
            data-testid="menu-item-description"
          />
          <div className="col-span-2">
            <ImageUploader
              storeId={storeId!}
              currentUrl={form.image_url}
              onUpload={(url) => setForm({ ...form, image_url: url })}
            />
          </div>
          <div className="col-span-2 flex gap-2">
            <button type="submit" className="px-6 py-2 bg-indigo-600 text-white rounded-lg min-h-[44px]" data-testid="menu-item-submit">
              {editingItem ? "Update" : "Create"}
            </button>
            {editingItem && (
              <button type="button" onClick={resetForm} className="px-6 py-2 border rounded-lg min-h-[44px]" data-testid="menu-item-cancel">
                Cancel
              </button>
            )}
          </div>
        </form>
      </div>

      {/* Menu Items List */}
      <div className="bg-white rounded-xl p-4 shadow-sm">
        <h2 className="font-semibold text-gray-700 mb-3">Menu Items</h2>
        <div className="space-y-2">
          {items.map((item) => (
            <div key={item.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg" data-testid={`menu-item-row-${item.id}`}>
              <div className="flex items-center gap-3">
                {item.image_url && (
                  <img src={item.image_url} alt={item.name} className="w-12 h-12 rounded object-cover" />
                )}
                <div>
                  <p className="font-medium">{item.name}</p>
                  <p className="text-sm text-gray-500">{item.price.toLocaleString()}</p>
                </div>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => handleEditItem(item)}
                  className="px-3 py-1 text-sm border rounded-lg min-h-[44px]"
                  data-testid={`menu-item-edit-${item.id}`}
                >
                  Edit
                </button>
                <button
                  onClick={() => handleDeleteItem(item.id)}
                  className="px-3 py-1 text-sm text-red-600 border border-red-300 rounded-lg min-h-[44px]"
                  data-testid={`menu-item-delete-${item.id}`}
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
          {items.length === 0 && <p className="text-gray-400 text-center py-4">No menu items</p>}
        </div>
      </div>
    </div>
  );
}
