# Performance Test Instructions

## Performance Requirements
- API response time: average < 500ms
- SSE event delivery: < 2 seconds
- Concurrent capacity: 50 table tablets + 5 admin sessions
- Order creation: < 500ms
- Session complete: < 1000ms

## Setup

### Prerequisites
- k6 (load testing tool): `brew install k6` or `snap install k6`
- Running backend with MySQL (not SQLite)

### Start Backend in Production-Like Mode
```bash
cd backend
source venv/bin/activate
APP_ENV=development uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
```

## Load Test Scenarios

### Scenario 1: Menu Browsing Load
```
Target: 50 concurrent virtual users
Duration: 2 minutes
Ramp-up: 30 seconds
Operations:
  - GET /api/stores/{id}/menu/categories
  - GET /api/stores/{id}/menu/items?category_id={id}
Expected: avg < 200ms, p95 < 500ms, 0% error rate
```

### Scenario 2: Order Creation Load
```
Target: 20 concurrent virtual users creating orders
Duration: 2 minutes
Ramp-up: 30 seconds
Operations:
  - POST /api/stores/{id}/orders (1-3 items per order)
Expected: avg < 500ms, p95 < 1000ms, 0% error rate
```

### Scenario 3: SSE Connection Stability
```
Target: 5 SSE connections (admin dashboards)
Duration: 5 minutes
Operations:
  - Connect to GET /api/stores/{id}/orders/stream
  - Measure event delivery latency
Expected: Events delivered < 2 seconds, no disconnects
```

### Scenario 4: Mixed Workload
```
Target: 50 tablets browsing/ordering + 5 admins on dashboard
Duration: 5 minutes
Operations:
  - 70% menu browsing
  - 20% order creation
  - 10% order status updates
Expected: avg < 500ms, error rate < 1%
```

## Running Tests

### Using k6 (Example Script)
```javascript
// save as load-test.js
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 50 },
    { duration: '2m', target: 50 },
    { duration: '30s', target: 0 },
  ],
};

const BASE_URL = 'http://localhost:8000/api';
const TOKEN = '__TABLET_JWT_TOKEN__'; // replace with valid token

export default function () {
  const headers = { Authorization: `Bearer ${TOKEN}` };

  // Menu browsing
  const cats = http.get(`${BASE_URL}/stores/1/menu/categories`, { headers });
  check(cats, { 'categories 200': (r) => r.status === 200 });

  const items = http.get(`${BASE_URL}/stores/1/menu/items`, { headers });
  check(items, { 'items 200': (r) => r.status === 200 });

  sleep(1);
}
```

### Execute
```bash
k6 run load-test.js
```

### Analyze Results
- Check avg/p95/p99 response times
- Check error rate
- Check throughput (requests/second)
- Monitor MySQL connections during test
- Monitor EC2 CPU/memory during test
