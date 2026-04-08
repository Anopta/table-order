# Functional Design Plan - Unit 3: Frontend Customer

## Overview
Design customer-facing React frontend: auto-login, menu browsing, cart, order creation, order history. Single SPA with routes under `/customer/*`.

---

## Plan Checklist

### Phase 1: Component Hierarchy and Routes
- [ ] Define route structure and page components
- [ ] Define component tree with props/state

### Phase 2: User Interaction Flows
- [ ] Define auto-login flow
- [ ] Define menu browsing and cart flow
- [ ] Define order creation and success flow
- [ ] Define order history flow

### Phase 3: State Management
- [ ] Define Redux slices (auth, menu, cart, orders)
- [ ] Define localStorage persistence strategy

---

## Questions

### Question 1
What CSS/styling approach should be used for the React frontend?

A) Tailwind CSS (utility-first, fast prototyping, widely adopted)
B) CSS Modules (scoped CSS, no external dependency)
C) styled-components (CSS-in-JS, component-level styling)
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 2
Should the customer menu page use a top tab bar or a side panel for category navigation?

A) Top horizontal tab bar (scrollable, touch-friendly, common for tablets)
B) Left side panel (always visible, good for many categories)
X) Other (please describe after [Answer]: tag below)

[Answer]: B
