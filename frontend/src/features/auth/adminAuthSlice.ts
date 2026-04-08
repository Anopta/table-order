import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import * as adminAuthApi from "@/api/adminAuth";

interface AdminAuthState {
  token: string | null;
  storeId: number | null;
  role: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  error: string | null;
}

const savedAdmin = localStorage.getItem("table_order_admin_auth");
const parsed = savedAdmin ? JSON.parse(savedAdmin) : null;

const initialState: AdminAuthState = {
  token: localStorage.getItem("table_order_admin_token"),
  storeId: parsed?.storeId ?? null,
  role: parsed?.role ?? null,
  isAuthenticated: !!localStorage.getItem("table_order_admin_token"),
  loading: false,
  error: null,
};

export const loginAdmin = createAsyncThunk(
  "adminAuth/login",
  async (data: { store_id: number; username: string; password: string }) => {
    const response = await adminAuthApi.adminLogin(data);
    return { ...response.data, store_id: data.store_id };
  }
);

const adminAuthSlice = createSlice({
  name: "adminAuth",
  initialState,
  reducers: {
    adminLogout(state) {
      state.token = null;
      state.storeId = null;
      state.role = null;
      state.isAuthenticated = false;
      localStorage.removeItem("table_order_admin_token");
      localStorage.removeItem("table_order_admin_auth");
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loginAdmin.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(loginAdmin.fulfilled, (state, action) => {
        state.loading = false;
        state.token = action.payload.access_token;
        state.storeId = action.payload.store_id;
        state.role = "admin";
        state.isAuthenticated = true;
        localStorage.setItem("table_order_admin_token", action.payload.access_token);
        localStorage.setItem(
          "table_order_admin_auth",
          JSON.stringify({ storeId: action.payload.store_id, role: "admin" })
        );
      })
      .addCase(loginAdmin.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message ?? "Login failed";
      });
  },
});

export const { adminLogout } = adminAuthSlice.actions;
export default adminAuthSlice.reducer;
