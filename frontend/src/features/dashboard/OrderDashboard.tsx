import { useCallback, useEffect, useState } from "react";
import { useAppDispatch, useAppSelector } from "@/app/hooks";
import { loadTables } from "./tableSlice";
import { loadOrders } from "@/features/orders/orderSlice";
import useSSE from "./useSSE";
import TableCard from "./TableCard";
import OrderDetailModal from "./OrderDetailModal";
import Loading from "@/components/common/Loading";
import type { Order } from "@/api/orders";

export default function OrderDashboard() {
  const dispatch = useAppDispatch();
  const storeId = useAppSelector((s) => s.adminAuth.storeId);
  const tables = useAppSelector((s) => s.tables.list);
  const orders = useAppSelector((s) => s.orders.list);
  const loading = useAppSelector((s) => s.tables.loading);
  const [selectedOrder, setSelectedOrder] = useState<Order | null>(null);
  const [filterTableId, setFilterTableId] = useState<number | null>(null);

  useEffect(() => {
    if (storeId) {
      dispatch(loadTables(storeId));
      dispatch(loadOrders({ storeId }));
    }
  }, [dispatch, storeId]);

  const handleSSEEvent = useCallback(() => {
    if (storeId) {
      dispatch(loadTables(storeId));
      dispatch(loadOrders({ storeId }));
    }
  }, [dispatch, storeId]);

  useSSE(storeId, handleSSEEvent);

  const filteredTables = filterTableId
    ? tables.filter((t) => t.id === filterTableId)
    : tables;

  const getTableOrders = (tableId: number) =>
    orders.filter((o) => o.table_id === tableId).slice(0, 5);

  if (loading) return <Loading />;

  return (
    <div className="p-6" data-testid="order-dashboard">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-800">Order Dashboard</h1>
        <select
          value={filterTableId ?? ""}
          onChange={(e) => setFilterTableId(e.target.value ? Number(e.target.value) : null)}
          className="border border-gray-300 rounded-lg px-3 py-2 min-h-[44px]"
          data-testid="dashboard-table-filter"
        >
          <option value="">All Tables</option>
          {tables.map((t) => (
            <option key={t.id} value={t.id}>
              Table {t.table_number}
            </option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
        {filteredTables.map((table) => (
          <TableCard
            key={table.id}
            table={table}
            orders={getTableOrders(table.id)}
            onOrderClick={setSelectedOrder}
          />
        ))}
      </div>

      {filteredTables.length === 0 && (
        <p className="text-gray-400 text-center py-10">No tables configured</p>
      )}

      {selectedOrder && (
        <OrderDetailModal
          order={selectedOrder}
          storeId={storeId!}
          onClose={() => setSelectedOrder(null)}
          onRefresh={handleSSEEvent}
        />
      )}
    </div>
  );
}
