# NFR Design Plan - Unit 1: Backend Foundation

## Overview
Incorporate NFR requirements into concrete design patterns and logical components for the backend foundation.

---

## Plan Checklist

### Phase 1: Security Patterns
- [x] Design middleware chain implementation pattern
- [x] Design JWT auth guard pattern with dependency injection
- [x] Design rate limiter implementation pattern
- [x] Design store isolation enforcement pattern

### Phase 2: Resilience Patterns
- [x] Design database error handling and retry pattern
- [x] Design graceful degradation pattern for health checks
- [x] Design global error handler pattern

### Phase 3: Performance Patterns
- [x] Design async request handling pattern
- [x] Design connection pool management pattern
- [x] Design secrets caching pattern (avoid repeated Secrets Manager calls)

### Phase 4: Logical Components
- [x] Define all logical components and their interactions
- [x] Define component initialization and lifecycle

---

## Questions

### Question 1
Should the backend use a dependency injection pattern for services (FastAPI's Depends()) or manual instantiation?

A) Full DI via FastAPI Depends() - services and repositories injected into route handlers (testable, standard FastAPI pattern)
B) Manual singleton instances - create services at startup, import where needed
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 2
How should AWS Secrets Manager values be cached to avoid repeated API calls?

A) Cache at startup only - load secrets once, restart to refresh (simple, sufficient for MVP)
B) Cache with TTL - refresh secrets every 1 hour automatically (handles secret rotation)
X) Other (please describe after [Answer]: tag below)

[Answer]: B
