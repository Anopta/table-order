import { Navigate } from "react-router-dom";
import { useAppSelector } from "@/app/hooks";

export default function AdminAuthGuard({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAppSelector((s) => s.adminAuth);

  if (!isAuthenticated) {
    return <Navigate to="/admin/login" replace />;
  }

  return <>{children}</>;
}
