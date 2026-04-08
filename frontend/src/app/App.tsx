import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import CustomerLayout from "@/layouts/CustomerLayout";
import AdminLayout from "@/layouts/AdminLayout";
import MenuPage from "@/features/menu/MenuPage";
import CartPage from "@/features/cart/CartPage";
import OrderSuccessPage from "@/features/orders/OrderSuccessPage";
import OrderHistoryPage from "@/features/orders/OrderHistoryPage";
import AdminLoginPage from "@/features/auth/AdminLoginPage";
import OrderDashboard from "@/features/dashboard/OrderDashboard";
import TableManagementPage from "@/features/table-management/TableManagementPage";
import MenuManagementPage from "@/features/menu-management/MenuManagementPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/customer/menu" replace />} />
        <Route path="/customer" element={<CustomerLayout />}>
          <Route path="menu" element={<MenuPage />} />
          <Route path="cart" element={<CartPage />} />
          <Route path="order-success" element={<OrderSuccessPage />} />
          <Route path="orders" element={<OrderHistoryPage />} />
        </Route>
        <Route path="/admin/login" element={<AdminLoginPage />} />
        <Route path="/admin" element={<AdminLayout />}>
          <Route path="dashboard" element={<OrderDashboard />} />
          <Route path="tables" element={<TableManagementPage />} />
          <Route path="menu" element={<MenuManagementPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
