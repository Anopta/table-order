import { useState } from "react";
import { Link, Outlet } from "react-router-dom";
import { useAppSelector } from "@/app/hooks";
import { selectCartCount } from "@/features/cart/cartSlice";
import AutoLoginGuard from "@/features/auth/AutoLoginGuard";
import SnakeGame from "@/features/games/SnakeGame";
import TableChat from "@/features/chat/TableChat";

export default function CustomerLayout() {
  const cartItems = useAppSelector((s) => s.cart.items);
  const count = selectCartCount(cartItems);
  const [showGame, setShowGame] = useState(false);
  const [showChat, setShowChat] = useState(false);

  return (
    <AutoLoginGuard>
      <div className="flex flex-col h-screen bg-gray-50">
        <header className="bg-white shadow-sm px-4 py-3 flex items-center justify-between shrink-0">
          <Link to="/customer/menu" className="text-lg font-bold text-gray-800" data-testid="header-logo">
            Table Order
          </Link>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowGame(true)}
              className="text-gray-500 hover:text-green-600 min-w-[44px] min-h-[44px] flex items-center justify-center text-xl"
              title="Play Snake"
              data-testid="header-game-button"
            >
              🎮
            </button>
            <button
              onClick={() => setShowChat(true)}
              className="text-gray-500 hover:text-blue-600 min-w-[44px] min-h-[44px] flex items-center justify-center text-xl"
              title="Table Chat"
              data-testid="header-chat-button"
            >
              💬
            </button>
            <Link
              to="/customer/orders"
              className="text-gray-600 hover:text-blue-600 min-w-[44px] min-h-[44px] flex items-center justify-center text-sm font-medium"
              data-testid="header-orders-link"
            >
              Orders
            </Link>
            <Link
              to="/customer/cart"
              className="relative text-gray-600 hover:text-blue-600 min-w-[44px] min-h-[44px] flex items-center justify-center text-sm font-medium"
              data-testid="header-cart-link"
            >
              Cart
              {count > 0 && (
                <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                  {count}
                </span>
              )}
            </Link>
          </div>
        </header>
        <main className="flex-1 overflow-auto">
          <Outlet />
        </main>
      </div>

      {showGame && <SnakeGame onClose={() => setShowGame(false)} />}
      {showChat && <TableChat onClose={() => setShowChat(false)} />}
    </AutoLoginGuard>
  );
}
