import type { Middleware } from "@reduxjs/toolkit";

const STORAGE_KEY = "table_order_cart";

export const cartLocalStorageMiddleware: Middleware =
  (store) => (next) => (action) => {
    const result = next(action);
    if (
      typeof action === "object" &&
      action !== null &&
      "type" in action &&
      typeof action.type === "string" &&
      action.type.startsWith("cart/")
    ) {
      const state = store.getState();
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state.cart.items));
    }
    return result;
  };
