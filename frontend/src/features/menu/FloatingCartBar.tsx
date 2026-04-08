import { useNavigate } from "react-router-dom";
import { useAppSelector } from "@/app/hooks";
import { selectCartCount, selectCartTotal } from "@/features/cart/cartSlice";

export default function FloatingCartBar() {
  const navigate = useNavigate();
  const items = useAppSelector((s) => s.cart.items);
  const count = selectCartCount(items);
  const total = selectCartTotal(items);

  if (count === 0) return null;

  return (
    <div className="fixed bottom-0 left-48 right-0 z-40 p-3 bg-white/95 backdrop-blur border-t border-gray-200 shadow-[0_-4px_20px_rgba(0,0,0,0.1)]">
      <button
        onClick={() => navigate("/customer/cart")}
        className="w-full max-w-2xl mx-auto flex items-center justify-between bg-blue-600 hover:bg-blue-700 text-white rounded-2xl px-6 py-4 transition-all active:scale-[0.98] min-h-[56px]"
        data-testid="floating-cart-bar"
      >
        <div className="flex items-center gap-3">
          <span className="bg-white/20 rounded-full w-8 h-8 flex items-center justify-center text-sm font-bold">
            {count}
          </span>
          <span className="font-semibold text-lg">View Cart</span>
        </div>
        <span className="font-bold text-lg">{total.toLocaleString()}</span>
      </button>
    </div>
  );
}
