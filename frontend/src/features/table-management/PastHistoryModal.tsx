import { useEffect, useState } from "react";
import * as tablesApi from "@/api/tables";
import type { OrderHistory } from "@/api/tables";

interface Props {
  storeId: number;
  tableId: number;
  onClose: () => void;
}

export default function PastHistoryModal({ storeId, tableId, onClose }: Props) {
  const [records, setRecords] = useState<OrderHistory[]>([]);
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [loading, setLoading] = useState(false);

  const loadHistory = async () => {
    setLoading(true);
    try {
      const params: Record<string, string> = {};
      if (dateFrom) params.date_from = dateFrom;
      if (dateTo) params.date_to = dateTo;
      const response = await tablesApi.fetchTableHistory(storeId, tableId, params);
      setRecords(response.data.items ?? []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, [storeId, tableId]);

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" data-testid="past-history-modal">
      <div className="bg-white rounded-2xl shadow-xl max-w-2xl w-full max-h-[80vh] flex flex-col">
        <div className="p-4 border-b flex items-center justify-between">
          <h2 className="text-lg font-bold">Past Order History</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 min-w-[44px] min-h-[44px] flex items-center justify-center"
            data-testid="history-modal-close"
          >
            X
          </button>
        </div>

        <div className="p-4 border-b flex gap-3 items-end">
          <div>
            <label className="block text-xs text-gray-500 mb-1">From</label>
            <input
              type="date"
              value={dateFrom}
              onChange={(e) => setDateFrom(e.target.value)}
              className="border rounded-lg px-3 py-2"
              data-testid="history-date-from"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">To</label>
            <input
              type="date"
              value={dateTo}
              onChange={(e) => setDateTo(e.target.value)}
              className="border rounded-lg px-3 py-2"
              data-testid="history-date-to"
            />
          </div>
          <button
            onClick={loadHistory}
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg min-h-[44px]"
            data-testid="history-filter-button"
          >
            Filter
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {loading && <p className="text-center text-gray-400">Loading...</p>}
          {!loading && records.length === 0 && (
            <p className="text-center text-gray-400">No past history</p>
          )}
          {records.map((record) => (
            <div key={record.id} className="bg-gray-50 rounded-lg p-4" data-testid={`history-record-${record.id}`}>
              <div className="flex justify-between text-sm text-gray-500 mb-2">
                <span>Session: {new Date(record.session_started_at).toLocaleString()}</span>
                <span>Completed: {new Date(record.session_completed_at).toLocaleString()}</span>
              </div>
              <div className="text-sm font-medium mb-1">
                {record.order_data.order_count} orders - Total: {record.order_data.total_session_amount.toLocaleString()}
              </div>
              {record.order_data.orders.map((order, idx) => (
                <div key={idx} className="ml-4 text-sm text-gray-600">
                  {order.order_number}: {order.items.map((i) => `${i.name} x${i.quantity}`).join(", ")} ({order.total_amount.toLocaleString()})
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
