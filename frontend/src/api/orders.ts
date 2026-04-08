import apiClient from "./client";

export interface OrderItem {
  id: number;
  menu_item_id: number;
  name: string;
  quantity: number;
  unit_price: number;
}

export interface Order {
  id: number;
  store_id: number;
  table_id: number;
  session_id: number;
  order_number: string;
  total_amount: number;
  status: "pending" | "preparing" | "completed";
  created_at: string;
  items: OrderItem[];
}

interface CreateOrderRequest {
  items: { menu_item_id: number; quantity: number }[];
}

interface PaginatedOrders {
  items: Order[];
  next_cursor: number | null;
}

export const createOrder = (storeId: number, data: CreateOrderRequest) =>
  apiClient.post<Order>(`/stores/${storeId}/orders`, data);

export const fetchOrders = (
  storeId: number,
  params: { session_id?: number; cursor?: number; limit?: number }
) => apiClient.get<PaginatedOrders>(`/stores/${storeId}/orders`, { params });
