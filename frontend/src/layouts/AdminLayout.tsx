import { useState } from "react";
import { Link, Outlet, useLocation } from "react-router-dom";
import { useAppDispatch } from "@/app/hooks";
import { adminLogout } from "@/features/auth/adminAuthSlice";
import AdminAuthGuard from "@/features/auth/AdminAuthGuard";
import AdminChat from "@/features/chat/AdminChat";

const NAV_ITEMS = [
  { path: "/admin/dashboard", label: "Dashboard" },
  { path: "/admin/tables", label: "Tables" },
  { path: "/admin/menu", label: "Menu" },
];

export default function AdminLayout() {
  const dispatch = useAppDispatch();
  const location = useLocation();
  const [showChat, setShowChat] = useState(false);

  return (
    <AdminAuthGuard>
      <div className="flex h-screen bg-gray-100">
        <aside className="w-56 bg-indigo-900 text-white flex flex-col shrink-0">
          <div className="p-4 text-lg font-bold border-b border-indigo-700">
            Admin Panel
          </div>
          <nav className="flex-1 py-4">
            {NAV_ITEMS.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`block px-4 py-3 text-sm font-medium hover:bg-indigo-800 min-h-[44px] ${
                  location.pathname === item.path ? "bg-indigo-800" : ""
                }`}
                data-testid={`admin-nav-${item.label.toLowerCase()}`}
              >
                {item.label}
              </Link>
            ))}
          </nav>
          <button
            onClick={() => setShowChat(true)}
            className="px-4 py-3 text-sm font-medium text-indigo-200 hover:text-white hover:bg-indigo-800 border-t border-indigo-700 min-h-[44px] flex items-center gap-2"
            data-testid="admin-chat-button"
          >
            <span className="text-lg">💬</span> Customer Chat
          </button>
          <button
            onClick={() => dispatch(adminLogout())}
            className="px-4 py-3 text-sm text-indigo-300 hover:text-white hover:bg-indigo-800 border-t border-indigo-700 min-h-[44px]"
            data-testid="admin-logout-button"
          >
            Logout
          </button>
        </aside>
        <main className="flex-1 overflow-auto">
          <Outlet />
        </main>
      </div>

      {showChat && <AdminChat onClose={() => setShowChat(false)} />}
    </AdminAuthGuard>
  );
}
