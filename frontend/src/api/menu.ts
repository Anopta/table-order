import apiClient from "./client";

export interface Category {
  id: number;
  store_id: number;
  name: string;
  display_order: number;
}

export interface MenuItem {
  id: number;
  store_id: number;
  category_id: number;
  name: string;
  price: number;
  description: string | null;
  image_url: string | null;
  display_order: number;
}

export const fetchCategories = (storeId: number) =>
  apiClient.get<Category[]>(`/stores/${storeId}/menu/categories`);

export const fetchMenuItems = (storeId: number, categoryId?: number) => {
  const params = categoryId ? { category_id: categoryId } : {};
  return apiClient.get<MenuItem[]>(`/stores/${storeId}/menu/items`, { params });
};
