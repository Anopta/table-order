import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/app/hooks";
import { loadOrders } from "./orderSlice";
import { useToast } from "@/components/common/Toast";
import useSSE from "@/features/dashboard/useSSE";
import Loading from "@/components/common/Loading";

const STATUS_COLORS: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-800",
  preparing: "bg-blue-100 text-blue-800",
  completed: "bg-green-100 text-green-800",
};

const STATUS_LABELS: Record<string, string> = {
  pending: "Pending",
  preparing: "Preparing",
  completed: "Completed",
};

export default function OrderHistoryPage() {
  const dispatch = useAppDispatch();
  const { showToast } = useToast();
  const { list, nextCursor, loading } = useAppSelector((s) => s.orders);
  const storeId = useAppSelector((s) => s.auth.storeId);

  useEffect(() => {
    if (storeId) {
      dispatch(loadOrders({ storeId }));
    }
  }, [dispatch, storeId]);

  const handleSSEEvent = useCallback(
    (event: { type: string; data: Record<string, unknown> }) => {
      if (storeId) {
        dispatch(loadOrders({ storeId }));
      }
      if (event.type === "order_updated") {
        const status = event.data.status as string;
        showToast(
          `Order status updated to ${STATUS_LABELS[status] ?? status}`,
          status === "completed" ? "success" : "info"
        );
      }
    },
    [dispatch, storeId, showToast]
  );

  useSSE(storeId, handleSSEEvent);

  const handleLoadMore = () => {
    if (storeId && nextCursor) {
      dispatch(loadOrders({ storeId, cursor: nextCursor }));
    }
  };

  return (
    <div className="max-w-2xl mx-auto p-4 space-y-4" data-testid="order-history-page">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-gray-800">Order History</h1>
        <span className="text-xs text-green-600 flex items-center gap-1">
          <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
          Live
        </span>
      </div>

      {list.length === 0 && !loading && (
        <p className="text-gray-400 text-center py-10">No orders yet</p>
      )}

      <div className="space-y-3">
        {list.map((order) => (
          <div
            key={order.id}
            className="bg-white rounded-lg p-4 shadow-sm transition-all duration-300"
            data-testid={`order-card-${order.id}`}
          >
            <div className="flex justify-between items-start mb-2">
              <div>
                <p className="font-semibold text-gray-800">{order.order_number}</p>
                <p className="text-xs text-gray-500">
                  {new Date(order.created_at).toLocaleString()}
                </p>
              </div>
              <span
                className={`px-3 py-1 rounded-full text-xs font-semibold transition-colors duration-500 ${STATUS_COLORS[order.status] ?? ""}`}
              >
                {STATUS_LABELS[order.status] ?? order.status}
              </span>
            </div>
            <div className="text-sm text-gray-600 space-y-1">
              {order.items.map((item) => (
                <div key={item.id} className="flex justify-between">
                  <span>
                    {item.name} x{item.quantity}
                  </span>
                  <span>{(item.unit_price * item.quantity).toLocaleString()}</span>
                </div>
              ))}
            </div>
            <div className="mt-2 pt-2 border-t flex justify-between font-bold">
              <span>Total</span>
              <span className="text-blue-600">{order.total_amount.toLocaleString()}</span>
            </div>
          </div>
        ))}
      </div>

      {loading && <Loading />}

      {nextCursor && !loading && (
        <button
          onClick={handleLoadMore}
          className="w-full py-3 text-blue-600 border border-blue-200 rounded-lg min-h-[44px]"
          data-testid="load-more-orders"
        >
          Load More
        </button>
      )}
    </div>
  );
}
