import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import * as authApi from "@/api/auth";

interface AuthState {
  token: string | null;
  storeId: number | null;
  tableId: number | null;
  tableNumber: number | null;
  role: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  error: string | null;
}

const savedAuth = localStorage.getItem("table_order_auth");
const parsed = savedAuth ? JSON.parse(savedAuth) : null;

const initialState: AuthState = {
  token: localStorage.getItem("table_order_token"),
  storeId: parsed?.storeId ?? null,
  tableId: parsed?.tableId ?? null,
  tableNumber: parsed?.tableNumber ?? null,
  role: parsed?.role ?? null,
  isAuthenticated: !!localStorage.getItem("table_order_token"),
  loading: false,
  error: null,
};

export const loginTable = createAsyncThunk(
  "auth/loginTable",
  async (data: { store_id: number; table_number: number; password: string }) => {
    const response = await authApi.tableLogin(data);
    return { ...response.data, store_id: data.store_id, table_number: data.table_number };
  }
);

export const verifyToken = createAsyncThunk("auth/verifyToken", async () => {
  const response = await authApi.verifyToken();
  return response.data;
});

const authSlice = createSlice({
  name: "auth",
  initialState,
  reducers: {
    logout(state) {
      state.token = null;
      state.storeId = null;
      state.tableId = null;
      state.tableNumber = null;
      state.role = null;
      state.isAuthenticated = false;
      localStorage.removeItem("table_order_token");
      localStorage.removeItem("table_order_auth");
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loginTable.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(loginTable.fulfilled, (state, action) => {
        state.loading = false;
        state.token = action.payload.access_token;
        state.storeId = action.payload.store_id;
        state.tableNumber = action.payload.table_number;
        state.role = "tablet";
        state.isAuthenticated = true;
        localStorage.setItem("table_order_token", action.payload.access_token);
        localStorage.setItem(
          "table_order_auth",
          JSON.stringify({
            storeId: action.payload.store_id,
            tableNumber: action.payload.table_number,
            role: "tablet",
          })
        );
      })
      .addCase(loginTable.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message ?? "Login failed";
      })
      .addCase(verifyToken.fulfilled, (state, action) => {
        if (!action.payload.valid) {
          state.isAuthenticated = false;
          state.token = null;
          localStorage.removeItem("table_order_token");
        }
      })
      .addCase(verifyToken.rejected, (state) => {
        state.isAuthenticated = false;
        state.token = null;
        localStorage.removeItem("table_order_token");
      });
  },
});

export const { logout } = authSlice.actions;
export default authSlice.reducer;
