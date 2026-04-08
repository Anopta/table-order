# Table Order Service Requirements Definition

## 1. Project Overview

### 1.1 Service Vision
A next-generation table order platform that provides customers with a convenient ordering experience and store operators with an efficient operational environment through a digital ordering system.

### 1.2 Core Value Proposition

**Customer Perspective**
- Instant ordering with no waiting time
- Intuitive and easy-to-use interface

**Store Operator Perspective**
- Labor cost reduction and operational efficiency improvement
- Real-time order management and monitoring

**Market Differentiation**
- Flexible structure applicable to various business types
- Intuitive admin tools

---

## 2. Service Components

### 2.1 Key Components
- **Customer Interface**: Order screen used by customers at the table (web UI running in browser)
- **Admin Interface**: Management screen used by store operators
- **Server System**: Order processing and data management
- **Data Store**: Store, menu, and order information storage

---

## 3. Core Functional Requirements

### 3.1 Customer Features

#### 3.1.1 Table Tablet Auto-Login and Session Management
**Purpose**: Automatic authentication so customers can order immediately without a separate login process

**Functional Requirements**:
- **Initial Setup (admin performs once)**:
  - Enter store identifier
  - Enter table number
  - Enter table password
  - Save login credentials locally
- **Auto-Login**:
  - After successful first login, auto-login using stored credentials

#### 3.1.2 Menu Browsing and Navigation
**Purpose**: Enable customers to easily browse and select store menus

**Functional Requirements**:
- **Default Screen**: Menu screen is always displayed as the default
- Category-based menu classification and display
- Menu detail information display
  - Menu name
  - Price
  - Menu description
  - Menu image
- Quick navigation between categories

**UI/UX Requirements**:
- Card-style menu layout
- Touch-friendly button size (minimum 44x44px)
- Clear visual hierarchy

#### 3.1.3 Cart Management
**Purpose**: Temporarily store and modify selected menus before ordering

**Functional Requirements**:
- Add/remove menu items
- Quantity adjustment (increase/decrease)
- Real-time total price calculation
- Clear cart
- Local storage (persists on page refresh)

**Data Management**:
- Client-side temporary storage (persists on page refresh)
- Server transmission only on order confirmation

#### 3.1.4 Order Creation
**Purpose**: Convert cart items into an actual order

**Functional Requirements**:
- Final order review
- Order confirmation button
- **Order Success Flow**:
  - Display order number
  - Automatically clear cart
  - Auto-redirect to menu screen
- Display error message on order failure and retain cart

**Order Information Includes**:
- Store identification info
- Table identification info
- Ordered menu list (menu name, quantity, unit price)
- Total order amount
- Session ID (for table session tracking)

#### 3.1.5 Order History
**Purpose**: View order history for the current table

**Functional Requirements**:
- Sorted by order time
- Per-order detail display
  - Order number
  - Order time
  - Ordered menus and quantities
  - Order amount
  - Order status (Pending/Preparing/Completed)
- Real-time order status update (optional)

**Data Filtering**:
- **Display only current table session orders** (exclude previous dining sessions)
- Exclude orders from completed service sessions
- Pagination or infinite scroll


### 3.2 Admin Features

#### 3.2.1 Store Authentication
**Purpose**: Admin access to their store management system

**Functional Requirements**:
- Store identifier input
- Username and password input
- **Session Management**:
  - 16-hour session duration
  - JWT token-based authentication
  - Session persists on browser refresh
  - Auto-logout after 16 hours

**Security Requirements**:
- Secure password storage (bcrypt hashing)
- Login attempt limiting
- Session-based authentication

#### 3.2.2 Real-time Order Monitoring
**Purpose**: View and manage incoming orders in real-time

**Functional Requirements**:
- **Real-time order list updates** (using Server-Sent Events)
- **Grid/Dashboard Layout**:
  - Per-table card display
  - Total order amount on each table card
  - Latest N orders preview
- Per-order detail display
  - Table number
  - Order number
  - Order time
  - Ordered menus and quantities (abbreviated)
  - Total amount
- **Order Card Click**: Full menu list detail view
- Order status change (Pending/Preparing/Completed)
- New order visual highlight (color change, animation)

**Update Method**:
- Server-Sent Events (SSE) based real-time communication
- Order displayed within 2 seconds

**UI Requirements**:
- Grid-style per-table layout
- Latest order highlight
- Per-table filtering


#### 3.2.3 Table Management
**Purpose**: Per-table order status management and session lifecycle management

**Functional Requirements**:

**1. Table Tablet Initial Setup**:
- Set table number and table password
- Create 16-hour session
- Save settings and activate auto-login

**2. Order Deletion (Admin Override)**:
- Delete specific order button
- Confirmation popup display
- Immediate order deletion
- Recalculate table total order amount
- Success/failure feedback

**3. Table Session Management**:
- Table session start (first order of session) and end management (service complete)
- Confirmation popup display
- On session end (service complete): move session order history to past records
- On session end (service complete): reset table current order list and total amount to zero
- New customers can start without previous order history
- Success/failure feedback

**4. Past Order History**:
- "Past History" button
- Per-table past order list display (reverse chronological)
- Each order info: order number, time, menu list, total amount, service completion time
- Date filtering
- "Close" button to return to dashboard

**Data Management**:
- Order history stored in database (OrderHistory table)
- Orders grouped by Session ID
- Completion time recorded

#### 3.2.4 Menu Management
**Purpose**: Dynamic menu information management

**Functional Requirements**:
- Menu listing (by category)
- Menu creation
  - Menu name
  - Price
  - Description
  - Category
  - Image URL
- Menu editing
- Menu deletion
- Menu display order adjustment

**Data Validation**:
- Required field validation
- Price range validation

---

## 4. MVP Development Scope

### Core Features (Required)
**Goal**: Implement basic ordering process

**Customer**:
- Table tablet auto-login and session management
- Menu browsing
- Cart management
- Order creation (5-second display then auto-redirect)
- Order history (current session only)

**Admin**:
- Store authentication (16-hour session)
- Real-time order monitoring (grid layout, SSE)
- Table management (initial setup, order deletion, service complete, past history)

---

## Appendix

### A. Terminology
- **MVP**: Minimum Viable Product
- **API**: Application Programming Interface
- **UI/UX**: User Interface / User Experience
- **Table Session**: The period from when a customer sits at a specific table and places their first order until the table's service is marked as complete. After session end, a new session starts when the next customer places their first order.
