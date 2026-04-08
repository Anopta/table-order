# Frontend Components - Unit 3: Customer

## Styling: Tailwind CSS
## Category Navigation: Left side panel

---

## 1. Route Structure

```
/                        → Redirect to /customer/menu
/customer/menu           → MenuPage (default/home)
/customer/cart           → CartPage
/customer/order-success  → OrderSuccessPage
/customer/orders         → OrderHistoryPage
/admin/*                 → (Unit 4)
```

## 2. Component Tree

```
App
└── BrowserRouter
    ├── /customer/* → CustomerLayout
    │   ├── AutoLoginGuard (checks JWT, auto-login)
    │   ├── Header (minimal: store name, cart icon with count, orders link)
    │   └── Outlet
    │       ├── MenuPage
    │       │   ├── CategorySidebar (left panel, scrollable)
    │       │   │   └── CategoryItem (x N, highlight active)
    │       │   └── MenuGrid (right area)
    │       │       └── MenuItemCard (x N)
    │       │           ├── Image
    │       │           ├── Name, Price, Description
    │       │           └── AddToCartButton (+/- quantity if in cart)
    │       ├── CartPage
    │       │   ├── CartItemRow (x N)
    │       │   │   ├── Item name, unit price
    │       │   │   ├── QuantityControl (-, count, +)
    │       │   │   └── RemoveButton
    │       │   ├── CartSummary (total items, total amount)
    │       │   ├── ClearCartButton
    │       │   └── OrderConfirmButton
    │       ├── OrderSuccessPage
    │       │   ├── Order number display
    │       │   ├── 5-second countdown
    │       │   └── Auto-redirect to /customer/menu
    │       └── OrderHistoryPage
    │           └── OrderCard (x N)
    │               ├── Order number, time, status badge
    │               ├── Item list (abbreviated)
    │               └── Total amount
    └── /admin/* → (Unit 4)
```

## 3. User Flows

### 3.1 Auto-Login Flow
```
App loads → AutoLoginGuard checks localStorage for JWT
  |-- JWT exists → verify via POST /auth/token/verify
  |   |-- Valid → proceed, store auth in Redux
  |   |-- Invalid → clear localStorage, show login error, retry
  |-- No JWT → show initial setup prompt (store_id, table_number, password)
  |   → POST /auth/table/login → store JWT in localStorage + Redux
```

### 3.2 Menu Browsing + Add to Cart
```
MenuPage loads → dispatch fetchCategories + fetchMenuItems
  → CategorySidebar renders categories (first selected by default)
  → MenuGrid shows items filtered by selected category
  → Click MenuItemCard "Add" → dispatch addItem to cartSlice
  → Cart icon in Header shows badge with item count
  → Click +/- on card → dispatch updateQuantity
```

### 3.3 Cart → Order
```
Navigate to /customer/cart
  → CartPage renders items from cartSlice (localStorage-persisted)
  → Adjust quantities, remove items
  → Click "Place Order" → dispatch createOrder thunk
    → POST /api/stores/{store_id}/orders with items
    → On success: clearCart, redirect to /customer/order-success?orderNumber=XXX
    → On failure: show error toast, keep cart
```

### 3.4 Order Success → Auto-redirect
```
OrderSuccessPage displays order number
  → 5-second countdown timer
  → Auto-redirect to /customer/menu
  → User can click "Back to Menu" immediately
```

### 3.5 Order History
```
Navigate to /customer/orders
  → dispatch fetchOrders (current session, cursor pagination)
  → OrderCard list with status badges (Pending=yellow, Preparing=blue, Completed=green)
  → Load more button (cursor-based)
```

## 4. Redux Store Structure

```
store
├── auth
│   ├── token: string | null
│   ├── storeId: number | null
│   ├── tableId: number | null
│   ├── tableNumber: number | null
│   ├── role: "tablet" | null
│   ├── isAuthenticated: boolean
│   └── loading: boolean
│
├── menu
│   ├── categories: Category[]
│   ├── items: MenuItem[]
│   ├── selectedCategoryId: number | null
│   └── loading: boolean
│
├── cart  (persisted to localStorage)
│   ├── items: CartItem[] (menuItemId, name, price, quantity, imageUrl)
│   └── totalAmount: number (derived)
│
└── orders
    ├── list: Order[]
    ├── nextCursor: number | null
    └── loading: boolean
```

## 5. Cart localStorage Persistence

- Key: `table_order_cart`
- Value: JSON stringified cart items array
- Sync: Redux middleware writes to localStorage on every cart action
- Load: On app init, hydrate cartSlice from localStorage
- Clear: On order success, remove key

## 6. API Integration Map

| Component | API Endpoint | Method |
|-----------|-------------|--------|
| AutoLoginGuard | /api/auth/table/login | POST |
| AutoLoginGuard | /api/auth/token/verify | POST |
| MenuPage | /api/stores/{id}/menu/categories | GET |
| MenuPage | /api/stores/{id}/menu/items | GET |
| CartPage | /api/stores/{id}/orders | POST |
| OrderHistoryPage | /api/stores/{id}/orders?session_id=X | GET |
