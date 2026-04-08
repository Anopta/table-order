import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";

export default function OrderSuccessPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const orderNumber = searchParams.get("orderNumber") ?? "";
  const [countdown, setCountdown] = useState(5);

  useEffect(() => {
    const timer = setInterval(() => {
      setCountdown((prev) => {
        if (prev <= 1) {
          clearInterval(timer);
          navigate("/customer/menu");
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [navigate]);

  return (
    <div
      className="flex flex-col items-center justify-center h-full text-center p-4"
      data-testid="order-success-page"
    >
      <div className="bg-green-50 rounded-2xl p-10 max-w-sm w-full">
        <div className="text-5xl mb-4">&#10003;</div>
        <h1 className="text-2xl font-bold text-green-700 mb-2">Order Placed!</h1>
        <p className="text-gray-600 mb-1">Order Number</p>
        <p className="text-3xl font-bold text-gray-800 mb-6" data-testid="order-number">
          {orderNumber}
        </p>
        <p className="text-sm text-gray-500">
          Redirecting to menu in {countdown}s...
        </p>
        <button
          onClick={() => navigate("/customer/menu")}
          className="mt-4 px-6 py-3 bg-green-600 text-white rounded-lg min-h-[44px]"
          data-testid="order-success-back"
        >
          Back to Menu
        </button>
      </div>
    </div>
  );
}
