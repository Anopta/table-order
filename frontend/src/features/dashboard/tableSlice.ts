import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import * as tablesApi from "@/api/tables";
import type { TableWithSession } from "@/api/tables";

interface TableState {
  list: TableWithSession[];
  loading: boolean;
}

const initialState: TableState = {
  list: [],
  loading: false,
};

export const loadTables = createAsyncThunk(
  "tables/load",
  async (storeId: number) => {
    const response = await tablesApi.fetchTables(storeId);
    return response.data;
  }
);

const tableSlice = createSlice({
  name: "tables",
  initialState,
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(loadTables.pending, (state) => {
        state.loading = true;
      })
      .addCase(loadTables.fulfilled, (state, action) => {
        state.loading = false;
        state.list = action.payload;
      });
  },
});

export default tableSlice.reducer;
