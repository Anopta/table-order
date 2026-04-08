import apiClient from "./client";

export interface TableWithSession {
  id: number;
  store_id: number;
  table_number: number;
  active_session_id: number | null;
  session_started_at: string | null;
  session_total_amount: number;
}

export interface OrderHistory {
  id: number;
  store_id: number;
  table_id: number;
  session_id: number;
  order_data: {
    orders: Array<{
      order_number: string;
      total_amount: number;
      status: string;
      items: Array<{ name: string; quantity: number; unit_price: number }>;
      created_at: string;
    }>;
    table_number: number;
    total_session_amount: number;
    order_count: number;
  };
  session_started_at: string;
  session_completed_at: string;
}

export const fetchTables = (storeId: number) =>
  apiClient.get<TableWithSession[]>(`/stores/${storeId}/tables`);

export const createTable = (storeId: number, data: { table_number: number; password: string }) =>
  apiClient.post(`/stores/${storeId}/tables`, data);

export const deleteTable = (storeId: number, tableId: number) =>
  apiClient.delete(`/stores/${storeId}/tables/${tableId}`);

export const completeSession = (storeId: number, tableId: number) =>
  apiClient.post(`/stores/${storeId}/tables/${tableId}/complete-session`);

export const fetchTableHistory = (
  storeId: number,
  tableId: number,
  params?: { date_from?: string; date_to?: string; cursor?: number; limit?: number }
) => apiClient.get(`/stores/${storeId}/tables/${tableId}/history`, { params });
