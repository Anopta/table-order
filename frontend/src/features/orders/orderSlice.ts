import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import * as ordersApi from "@/api/orders";
import type { Order } from "@/api/orders";

interface OrderState {
  list: Order[];
  nextCursor: number | null;
  loading: boolean;
  error: string | null;
  lastCreatedOrderNumber: string | null;
}

const initialState: OrderState = {
  list: [],
  nextCursor: null,
  loading: false,
  error: null,
  lastCreatedOrderNumber: null,
};

export const createOrder = createAsyncThunk(
  "orders/create",
  async ({
    storeId,
    items,
  }: {
    storeId: number;
    items: { menu_item_id: number; quantity: number }[];
  }) => {
    const response = await ordersApi.createOrder(storeId, { items });
    return response.data;
  }
);

export const loadOrders = createAsyncThunk(
  "orders/load",
  async ({
    storeId,
    sessionId,
    cursor,
  }: {
    storeId: number;
    sessionId?: number;
    cursor?: number;
  }) => {
    const response = await ordersApi.fetchOrders(storeId, {
      session_id: sessionId,
      cursor,
      limit: 20,
    });
    return { data: response.data, append: !!cursor };
  }
);

const orderSlice = createSlice({
  name: "orders",
  initialState,
  reducers: {
    clearLastOrder(state) {
      state.lastCreatedOrderNumber = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(createOrder.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createOrder.fulfilled, (state, action) => {
        state.loading = false;
        state.lastCreatedOrderNumber = action.payload.order_number;
      })
      .addCase(createOrder.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message ?? "Order creation failed";
      })
      .addCase(loadOrders.pending, (state) => {
        state.loading = true;
      })
      .addCase(loadOrders.fulfilled, (state, action) => {
        state.loading = false;
        if (action.payload.append) {
          state.list = [...state.list, ...action.payload.data.items];
        } else {
          state.list = action.payload.data.items;
        }
        state.nextCursor = action.payload.data.next_cursor;
      });
  },
});

export const { clearLastOrder } = orderSlice.actions;
export default orderSlice.reducer;
