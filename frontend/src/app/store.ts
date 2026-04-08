import { configureStore } from "@reduxjs/toolkit";
import authReducer from "@/features/auth/authSlice";
import adminAuthReducer from "@/features/auth/adminAuthSlice";
import menuReducer from "@/features/menu/menuSlice";
import cartReducer from "@/features/cart/cartSlice";
import orderReducer from "@/features/orders/orderSlice";
import tableReducer from "@/features/dashboard/tableSlice";
import { cartLocalStorageMiddleware } from "@/features/cart/cartMiddleware";

export const store = configureStore({
  reducer: {
    auth: authReducer,
    adminAuth: adminAuthReducer,
    menu: menuReducer,
    cart: cartReducer,
    orders: orderReducer,
    tables: tableReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware().concat(cartLocalStorageMiddleware),
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
