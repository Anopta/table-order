import { useState } from "react";
import type { Order } from "@/api/orders";
import { updateOrderStatus, deleteOrder } from "@/api/adminOrders";

const STATUS_FLOW: Record<string, string> = {
  pending: "preparing",
  preparing: "completed",
};

interface Props {
  order: Order;
  storeId: number;
  onClose: () => void;
  onRefresh: () => void;
}

export default function OrderDetailModal({ order, storeId, onClose, onRefresh }: Props) {
  const [loading, setLoading] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const nextStatus = STATUS_FLOW[order.status];

  const handleStatusChange = async () => {
    if (!nextStatus) return;
    setLoading(true);
    try {
      await updateOrderStatus(storeId, order.id, nextStatus);
      onRefresh();
      onClose();
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    setLoading(true);
    try {
      await deleteOrder(storeId, order.id);
      onRefresh();
      onClose();
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" data-testid="order-detail-modal">
      <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6 space-y-4">
        <div className="flex justify-between items-start">
          <div>
            <h2 className="text-xl font-bold">{order.order_number}</h2>
            <p className="text-sm text-gray-500">
              {new Date(order.created_at).toLocaleString()}
            </p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 min-w-[44px] min-h-[44px] flex items-center justify-center"
            data-testid="modal-close-button"
          >
            X
          </button>
        </div>

        <div className="space-y-2">
          {order.items.map((item) => (
            <div key={item.id} className="flex justify-between text-sm">
              <span>
                {item.name} x{item.quantity}
              </span>
              <span>{(item.unit_price * item.quantity).toLocaleString()}</span>
            </div>
          ))}
          <div className="pt-2 border-t flex justify-between font-bold text-lg">
            <span>Total</span>
            <span className="text-blue-600">{order.total_amount.toLocaleString()}</span>
          </div>
        </div>

        <div className="flex gap-3">
          {nextStatus && (
            <button
              onClick={handleStatusChange}
              disabled={loading}
              className="flex-1 py-3 bg-blue-600 text-white rounded-lg font-semibold min-h-[44px] disabled:opacity-50"
              data-testid="modal-status-button"
            >
              Mark as {nextStatus}
            </button>
          )}
          {!showDeleteConfirm ? (
            <button
              onClick={() => setShowDeleteConfirm(true)}
              className="py-3 px-4 border border-red-300 text-red-600 rounded-lg min-h-[44px]"
              data-testid="modal-delete-button"
            >
              Delete
            </button>
          ) : (
            <button
              onClick={handleDelete}
              disabled={loading}
              className="py-3 px-4 bg-red-600 text-white rounded-lg font-semibold min-h-[44px] disabled:opacity-50"
              data-testid="modal-confirm-delete-button"
            >
              Confirm Delete
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
