import apiClient from "./client";
import type { Order } from "./orders";

export const updateOrderStatus = (storeId: number, orderId: number, status: string) =>
  apiClient.put<Order>(`/stores/${storeId}/orders/${orderId}/status`, { status });

export const deleteOrder = (storeId: number, orderId: number) =>
  apiClient.delete(`/stores/${storeId}/orders/${orderId}`);
