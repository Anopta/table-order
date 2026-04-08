# Requirements Verification Questions

Please answer the following questions to help clarify technical and architectural decisions for the table order service. Fill in the letter choice after each [Answer]: tag.

---

## Question 1
Which backend (server) technology stack would you like to use?

A) Node.js + Express (JavaScript/TypeScript)
B) Python + FastAPI
C) Java + Spring Boot
D) Go + Gin/Echo
X) Other (please describe after [Answer]: tag below)

[B]: 

## Question 2
Which frontend (customer + admin UI) technology stack would you like to use?

A) React (JavaScript/TypeScript)
B) Vue.js
C) Next.js (React-based fullstack)
D) Vanilla HTML/CSS/JavaScript (no framework)
X) Other (please describe after [Answer]: tag below)

[A]: 

## Question 3
Which database would you like to use?

A) PostgreSQL (relational)
B) MySQL (relational)
C) SQLite (lightweight relational, suitable for dev/small scale)
D) MongoDB (NoSQL document)
X) Other (please describe after [Answer]: tag below)

[B]: 

## Question 4
What is your planned deployment environment?

A) AWS Cloud (EC2, RDS, etc.)
B) Local/on-premises server
C) Docker container-based (deployment environment TBD)
D) No deployment consideration (run in development environment only)
X) Other (please describe after [Answer]: tag below)

[A]: 

## Question 5
How do you plan to manage menu images? (Requirements specify image URL)

A) Direct external image URL input (no separate upload)
B) Upload image files to server and serve as static files
C) Upload to cloud storage (S3, etc.)
X) Other (please describe after [Answer]: tag below)

[C]: 

## Question 6
Is this service for a single store or multi-store (multi-tenant)?

A) Single store only (operates one store)
B) Multi-store support (multiple stores operate independently)
X) Other (please describe after [Answer]: tag below)

[B]: 

## Question 7
What is the expected concurrent access scale?

A) Small (1 store, 10 tables or fewer)
B) Medium (1-5 stores, 50 tables or fewer)
C) Large (5+ stores, 100+ tables)
D) Scale not considered (MVP/prototype level)
X) Other (please describe after [Answer]: tag below)

[B]: 

## Question 8
How long should past order history data be retained?

A) 30 days
B) 90 days
C) 1 year
D) Indefinite retention
X) Other (please describe after [Answer]: tag below)

[A]: 

## Question 9
How would you like to structure the customer UI and admin UI?

A) Single web application separated by URL routes (e.g., /customer, /admin)
B) Two separate web applications
X) Other (please describe after [Answer]: tag below)

[A]: 

## Question 10: Security Extensions
Should security extension rules be enforced for this project?

A) Yes - Enforce all security rules as blocking constraints (recommended for production-grade applications)
B) No - Skip all security rules (suitable for PoCs, prototypes, and experimental projects)
X) Other (please describe after [Answer]: tag below)

[A]: 
