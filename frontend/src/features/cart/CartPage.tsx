import { useNavigate } from "react-router-dom";
import { useAppDispatch, useAppSelector } from "@/app/hooks";
import {
  clearCart,
  removeItem,
  selectCartTotal,
  updateQuantity,
} from "./cartSlice";
import { createOrder } from "@/features/orders/orderSlice";
import { useToast } from "@/components/common/Toast";

export default function CartPage() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { showToast } = useToast();
  const cartItems = useAppSelector((s) => s.cart.items);
  const storeId = useAppSelector((s) => s.auth.storeId);
  const { loading, error } = useAppSelector((s) => s.orders);
  const total = selectCartTotal(cartItems);

  const handleOrder = async () => {
    if (!storeId || cartItems.length === 0) return;
    const result = await dispatch(
      createOrder({
        storeId,
        items: cartItems.map((i) => ({
          menu_item_id: i.menuItemId,
          quantity: i.quantity,
        })),
      })
    );
    if (createOrder.fulfilled.match(result)) {
      dispatch(clearCart());
      showToast("Order placed successfully!", "success");
      navigate(`/customer/order-success?orderNumber=${result.payload.order_number}`);
    } else {
      showToast("Failed to place order", "error");
    }
  };

  if (cartItems.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-gray-400" data-testid="cart-empty">
        <p className="text-lg">Cart is empty</p>
        <button
          onClick={() => navigate("/customer/menu")}
          className="mt-4 px-6 py-3 bg-blue-600 text-white rounded-lg min-h-[44px]"
          data-testid="cart-browse-menu"
        >
          Browse Menu
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto p-4 space-y-4" data-testid="cart-page">
      <h1 className="text-xl font-bold text-gray-800">Your Cart</h1>
      {error && <p className="text-red-500 text-sm">{error}</p>}

      <div className="space-y-3">
        {cartItems.map((item) => (
          <div
            key={item.menuItemId}
            className="bg-white rounded-lg p-4 flex items-center justify-between shadow-sm"
            data-testid={`cart-item-${item.menuItemId}`}
          >
            <div>
              <p className="font-medium text-gray-800">{item.name}</p>
              <p className="text-sm text-gray-500">
                {item.price.toLocaleString()} each
              </p>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={() =>
                  dispatch(updateQuantity({ menuItemId: item.menuItemId, quantity: item.quantity - 1 }))
                }
                className="w-9 h-9 rounded-full bg-gray-200 font-bold min-w-[44px] min-h-[44px] flex items-center justify-center"
                data-testid={`cart-decrease-${item.menuItemId}`}
              >
                -
              </button>
              <span className="font-semibold w-6 text-center">{item.quantity}</span>
              <button
                onClick={() =>
                  dispatch(updateQuantity({ menuItemId: item.menuItemId, quantity: item.quantity + 1 }))
                }
                className="w-9 h-9 rounded-full bg-blue-600 text-white font-bold min-w-[44px] min-h-[44px] flex items-center justify-center"
                data-testid={`cart-increase-${item.menuItemId}`}
              >
                +
              </button>
              <button
                onClick={() => dispatch(removeItem(item.menuItemId))}
                className="ml-2 text-red-500 hover:text-red-700 min-w-[44px] min-h-[44px] flex items-center justify-center"
                data-testid={`cart-remove-${item.menuItemId}`}
              >
                Remove
              </button>
            </div>
          </div>
        ))}
      </div>

      <div className="bg-white rounded-lg p-4 shadow-sm space-y-3">
        <div className="flex justify-between text-lg font-bold">
          <span>Total</span>
          <span className="text-blue-600">{total.toLocaleString()}</span>
        </div>
        <div className="flex gap-3">
          <button
            onClick={() => dispatch(clearCart())}
            className="flex-1 py-3 border border-gray-300 rounded-lg text-gray-600 min-h-[44px]"
            data-testid="cart-clear-button"
          >
            Clear Cart
          </button>
          <button
            onClick={handleOrder}
            disabled={loading}
            className="flex-1 py-3 bg-blue-600 text-white rounded-lg font-semibold min-h-[44px] disabled:opacity-50"
            data-testid="cart-order-button"
          >
            {loading ? "Placing Order..." : "Place Order"}
          </button>
        </div>
      </div>
    </div>
  );
}
