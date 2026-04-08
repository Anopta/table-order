import apiClient from "./client";
import type { Category, MenuItem } from "./menu";

export const createCategory = (storeId: number, data: { name: string; display_order: number }) =>
  apiClient.post<Category>(`/stores/${storeId}/menu/categories`, data);

export const updateCategory = (storeId: number, categoryId: number, data: { name?: string; display_order?: number }) =>
  apiClient.put<Category>(`/stores/${storeId}/menu/categories/${categoryId}`, data);

export const deleteCategory = (storeId: number, categoryId: number) =>
  apiClient.delete(`/stores/${storeId}/menu/categories/${categoryId}`);

export const createMenuItem = (storeId: number, data: {
  category_id: number; name: string; price: number;
  description?: string; image_url?: string; display_order?: number;
}) => apiClient.post<MenuItem>(`/stores/${storeId}/menu/items`, data);

export const updateMenuItem = (storeId: number, itemId: number, data: {
  name?: string; price?: number; description?: string;
  category_id?: number; image_url?: string; display_order?: number;
}) => apiClient.put<MenuItem>(`/stores/${storeId}/menu/items/${itemId}`, data);

export const deleteMenuItem = (storeId: number, itemId: number) =>
  apiClient.delete(`/stores/${storeId}/menu/items/${itemId}`);

export const getUploadUrl = (storeId: number, data: { filename: string; content_type: string }) =>
  apiClient.post<{ upload_url: string; image_url: string }>(`/stores/${storeId}/menu/upload-url`, data);
