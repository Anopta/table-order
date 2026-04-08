import { useEffect, useState } from "react";
import { useAppDispatch, useAppSelector } from "@/app/hooks";
import { loginTable, verifyToken } from "./authSlice";
import Loading from "@/components/common/Loading";

export default function AutoLoginGuard({ children }: { children: React.ReactNode }) {
  const dispatch = useAppDispatch();
  const { isAuthenticated, loading, error } = useAppSelector((s) => s.auth);
  const [showSetup, setShowSetup] = useState(false);
  const [storeId, setStoreId] = useState("");
  const [tableNumber, setTableNumber] = useState("");
  const [password, setPassword] = useState("");

  useEffect(() => {
    if (isAuthenticated) {
      dispatch(verifyToken());
    } else {
      setShowSetup(true);
    }
  }, []);

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    dispatch(
      loginTable({
        store_id: Number(storeId),
        table_number: Number(tableNumber),
        password,
      })
    );
  };

  if (loading) return <Loading />;

  if (isAuthenticated) return <>{children}</>;

  if (showSetup || !isAuthenticated) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50 p-4">
        <form
          onSubmit={handleLogin}
          className="bg-white rounded-2xl shadow-lg p-8 w-full max-w-sm space-y-4"
          data-testid="table-login-form"
        >
          <h2 className="text-xl font-bold text-center text-gray-800">Table Setup</h2>
          {error && <p className="text-red-500 text-sm text-center">{error}</p>}
          <input
            type="number"
            placeholder="Store ID"
            value={storeId}
            onChange={(e) => setStoreId(e.target.value)}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg text-lg"
            required
            min={1}
            data-testid="table-login-store-id"
          />
          <input
            type="number"
            placeholder="Table Number"
            value={tableNumber}
            onChange={(e) => setTableNumber(e.target.value)}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg text-lg"
            required
            min={1}
            data-testid="table-login-table-number"
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg text-lg"
            required
            minLength={8}
            data-testid="table-login-password"
          />
          <button
            type="submit"
            className="w-full py-3 bg-blue-600 text-white rounded-lg text-lg font-semibold hover:bg-blue-700 min-h-[44px]"
            data-testid="table-login-submit"
          >
            Connect
          </button>
        </form>
      </div>
    );
  }

  return null;
}
