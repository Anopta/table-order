import { createAsyncThunk, createSlice, PayloadAction } from "@reduxjs/toolkit";
import * as menuApi from "@/api/menu";
import type { Category, MenuItem } from "@/api/menu";

interface MenuState {
  categories: Category[];
  items: MenuItem[];
  selectedCategoryId: number | null;
  loading: boolean;
}

const initialState: MenuState = {
  categories: [],
  items: [],
  selectedCategoryId: null,
  loading: false,
};

export const loadCategories = createAsyncThunk(
  "menu/loadCategories",
  async (storeId: number) => {
    const response = await menuApi.fetchCategories(storeId);
    return response.data;
  }
);

export const loadMenuItems = createAsyncThunk(
  "menu/loadMenuItems",
  async ({ storeId, categoryId }: { storeId: number; categoryId?: number }) => {
    const response = await menuApi.fetchMenuItems(storeId, categoryId);
    return response.data;
  }
);

const menuSlice = createSlice({
  name: "menu",
  initialState,
  reducers: {
    selectCategory(state, action: PayloadAction<number | null>) {
      state.selectedCategoryId = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loadCategories.pending, (state) => {
        state.loading = true;
      })
      .addCase(loadCategories.fulfilled, (state, action) => {
        state.categories = action.payload;
        if (action.payload.length > 0 && !state.selectedCategoryId) {
          state.selectedCategoryId = action.payload[0].id;
        }
        state.loading = false;
      })
      .addCase(loadMenuItems.fulfilled, (state, action) => {
        state.items = action.payload;
        state.loading = false;
      });
  },
});

export const { selectCategory } = menuSlice.actions;
export default menuSlice.reducer;
