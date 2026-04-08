import { useEffect, useState } from "react";
import { useAppDispatch, useAppSelector } from "@/app/hooks";
import { loadTables } from "@/features/dashboard/tableSlice";
import * as tablesApi from "@/api/tables";
import Loading from "@/components/common/Loading";
import PastHistoryModal from "./PastHistoryModal";

export default function TableManagementPage() {
  const dispatch = useAppDispatch();
  const storeId = useAppSelector((s) => s.adminAuth.storeId);
  const tables = useAppSelector((s) => s.tables.list);
  const loading = useAppSelector((s) => s.tables.loading);
  const [tableNumber, setTableNumber] = useState("");
  const [password, setPassword] = useState("");
  const [historyTableId, setHistoryTableId] = useState<number | null>(null);
  const [confirmAction, setConfirmAction] = useState<{ type: string; id: number } | null>(null);

  useEffect(() => {
    if (storeId) dispatch(loadTables(storeId));
  }, [dispatch, storeId]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!storeId) return;
    await tablesApi.createTable(storeId, {
      table_number: Number(tableNumber),
      password,
    });
    setTableNumber("");
    setPassword("");
    dispatch(loadTables(storeId));
  };

  const handleCompleteSession = async (tableId: number) => {
    if (!storeId) return;
    await tablesApi.completeSession(storeId, tableId);
    setConfirmAction(null);
    dispatch(loadTables(storeId));
  };

  const handleDeleteTable = async (tableId: number) => {
    if (!storeId) return;
    await tablesApi.deleteTable(storeId, tableId);
    setConfirmAction(null);
    dispatch(loadTables(storeId));
  };

  if (loading) return <Loading />;

  return (
    <div className="p-6 max-w-4xl" data-testid="table-management-page">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">Table Management</h1>

      <form onSubmit={handleCreate} className="bg-white rounded-xl p-4 shadow-sm mb-6 flex gap-3 items-end" data-testid="table-create-form">
        <div className="flex-1">
          <label className="block text-sm font-medium text-gray-700 mb-1">Table Number</label>
          <input
            type="number"
            value={tableNumber}
            onChange={(e) => setTableNumber(e.target.value)}
            className="w-full px-3 py-2 border rounded-lg"
            required
            min={1}
            data-testid="table-create-number"
          />
        </div>
        <div className="flex-1">
          <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-3 py-2 border rounded-lg"
            required
            minLength={8}
            data-testid="table-create-password"
          />
        </div>
        <button
          type="submit"
          className="px-6 py-2 bg-indigo-600 text-white rounded-lg min-h-[44px]"
          data-testid="table-create-submit"
        >
          Add Table
        </button>
      </form>

      <div className="space-y-3">
        {tables.map((table) => (
          <div key={table.id} className="bg-white rounded-xl p-4 shadow-sm flex items-center justify-between" data-testid={`table-row-${table.id}`}>
            <div>
              <span className="font-bold text-lg">Table {table.table_number}</span>
              {table.active_session_id && (
                <span className="ml-3 text-sm text-blue-600">
                  Active session - Total: {table.session_total_amount.toLocaleString()}
                </span>
              )}
              {!table.active_session_id && (
                <span className="ml-3 text-sm text-gray-400">No active session</span>
              )}
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setHistoryTableId(table.id)}
                className="px-3 py-2 text-sm border border-gray-300 rounded-lg min-h-[44px]"
                data-testid={`table-history-${table.id}`}
              >
                Past History
              </button>
              {table.active_session_id && (
                confirmAction?.type === "complete" && confirmAction.id === table.id ? (
                  <button
                    onClick={() => handleCompleteSession(table.id)}
                    className="px-3 py-2 text-sm bg-orange-600 text-white rounded-lg min-h-[44px]"
                    data-testid={`table-confirm-complete-${table.id}`}
                  >
                    Confirm Complete
                  </button>
                ) : (
                  <button
                    onClick={() => setConfirmAction({ type: "complete", id: table.id })}
                    className="px-3 py-2 text-sm bg-orange-500 text-white rounded-lg min-h-[44px]"
                    data-testid={`table-complete-${table.id}`}
                  >
                    Complete Session
                  </button>
                )
              )}
              {!table.active_session_id && (
                confirmAction?.type === "delete" && confirmAction.id === table.id ? (
                  <button
                    onClick={() => handleDeleteTable(table.id)}
                    className="px-3 py-2 text-sm bg-red-600 text-white rounded-lg min-h-[44px]"
                    data-testid={`table-confirm-delete-${table.id}`}
                  >
                    Confirm Delete
                  </button>
                ) : (
                  <button
                    onClick={() => setConfirmAction({ type: "delete", id: table.id })}
                    className="px-3 py-2 text-sm text-red-600 border border-red-300 rounded-lg min-h-[44px]"
                    data-testid={`table-delete-${table.id}`}
                  >
                    Delete
                  </button>
                )
              )}
            </div>
          </div>
        ))}
      </div>

      {historyTableId && storeId && (
        <PastHistoryModal
          storeId={storeId}
          tableId={historyTableId}
          onClose={() => setHistoryTableId(null)}
        />
      )}
    </div>
  );
}
