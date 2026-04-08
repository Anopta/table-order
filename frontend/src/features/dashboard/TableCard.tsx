import type { TableWithSession } from "@/api/tables";
import type { Order } from "@/api/orders";

const STATUS_COLORS: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-800",
  preparing: "bg-blue-100 text-blue-800",
  completed: "bg-green-100 text-green-800",
};

interface Props {
  table: TableWithSession;
  orders: Order[];
  onOrderClick: (order: Order) => void;
}

export default function TableCard({ table, orders, onOrderClick }: Props) {
  const hasActiveSession = !!table.active_session_id;
  const hasNewOrders = orders.some((o) => o.status === "pending");

  return (
    <div
      className={`bg-white rounded-xl shadow-sm border-2 p-4 transition-all ${
        hasNewOrders
          ? "border-yellow-400 animate-pulse ring-2 ring-yellow-200"
          : hasActiveSession
          ? "border-blue-200"
          : "border-gray-100"
      }`}
      data-testid={`table-card-${table.id}`}
    >
      <div className="flex justify-between items-center mb-3">
        <h3 className="text-lg font-bold text-gray-800">
          Table {table.table_number}
        </h3>
        <span className="text-lg font-bold text-blue-600">
          {table.session_total_amount.toLocaleString()}
        </span>
      </div>

      {!hasActiveSession && (
        <p className="text-sm text-gray-400">No active session</p>
      )}

      {orders.length > 0 && (
        <div className="space-y-2 mt-2">
          {orders.map((order) => (
            <button
              key={order.id}
              onClick={() => onOrderClick(order)}
              className="w-full text-left bg-gray-50 rounded-lg p-2 hover:bg-gray-100 transition-colors"
              data-testid={`order-preview-${order.id}`}
            >
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">{order.order_number}</span>
                <span className={`text-xs px-2 py-0.5 rounded-full ${STATUS_COLORS[order.status] ?? ""}`}>
                  {order.status}
                </span>
              </div>
              <p className="text-xs text-gray-500 mt-1">
                {order.items.map((i) => `${i.name} x${i.quantity}`).join(", ")}
              </p>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
