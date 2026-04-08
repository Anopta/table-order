import { createSlice, PayloadAction } from "@reduxjs/toolkit";

export interface CartItem {
  menuItemId: number;
  name: string;
  price: number;
  quantity: number;
  imageUrl: string | null;
}

interface CartState {
  items: CartItem[];
}

const STORAGE_KEY = "table_order_cart";

function loadCart(): CartItem[] {
  const saved = localStorage.getItem(STORAGE_KEY);
  return saved ? JSON.parse(saved) : [];
}

const initialState: CartState = {
  items: loadCart(),
};

const cartSlice = createSlice({
  name: "cart",
  initialState,
  reducers: {
    addItem(state, action: PayloadAction<Omit<CartItem, "quantity">>) {
      const existing = state.items.find(
        (i) => i.menuItemId === action.payload.menuItemId
      );
      if (existing) {
        existing.quantity += 1;
      } else {
        state.items.push({ ...action.payload, quantity: 1 });
      }
    },
    removeItem(state, action: PayloadAction<number>) {
      state.items = state.items.filter(
        (i) => i.menuItemId !== action.payload
      );
    },
    updateQuantity(
      state,
      action: PayloadAction<{ menuItemId: number; quantity: number }>
    ) {
      const item = state.items.find(
        (i) => i.menuItemId === action.payload.menuItemId
      );
      if (item) {
        if (action.payload.quantity <= 0) {
          state.items = state.items.filter(
            (i) => i.menuItemId !== action.payload.menuItemId
          );
        } else {
          item.quantity = action.payload.quantity;
        }
      }
    },
    clearCart(state) {
      state.items = [];
    },
  },
});

export const { addItem, removeItem, updateQuantity, clearCart } =
  cartSlice.actions;

export const selectCartTotal = (items: CartItem[]) =>
  items.reduce((sum, item) => sum + item.price * item.quantity, 0);

export const selectCartCount = (items: CartItem[]) =>
  items.reduce((sum, item) => sum + item.quantity, 0);

export default cartSlice.reducer;
