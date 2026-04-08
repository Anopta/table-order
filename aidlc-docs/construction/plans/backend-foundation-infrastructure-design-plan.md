# Infrastructure Design Plan - Unit 1: Backend Foundation

## Overview
Map the backend foundation logical components to specific AWS services and define deployment architecture.

---

## Plan Checklist

### Phase 1: Compute Infrastructure
- [x] Define EC2 instance type and configuration
- [x] Define application deployment approach (direct or containerized)

### Phase 2: Database Infrastructure
- [x] Define RDS MySQL configuration (instance, storage, encryption)
- [x] Define network placement and security groups

### Phase 3: Storage Infrastructure
- [x] Define S3 bucket configuration (encryption, access, CORS)

### Phase 4: Networking
- [x] Define VPC, subnets, and security groups
- [x] Define load balancer configuration (if needed)

### Phase 5: Security Infrastructure
- [x] Define IAM roles and policies
- [x] Define Secrets Manager configuration

### Phase 6: Monitoring Infrastructure
- [x] Define CloudWatch logging and metrics
- [x] Define alerting configuration

---

## Questions

### Question 1
How should the FastAPI application be deployed on EC2?

A) Direct deployment - Python virtualenv on EC2, managed by systemd, nginx as reverse proxy
B) Docker container on EC2 - Dockerized app, docker-compose for orchestration
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 2
Should a load balancer (ALB) be placed in front of the EC2 instance?

A) Yes - ALB for TLS termination, health checks, and future horizontal scaling
B) No - Direct EC2 access, TLS handled by nginx on the instance (simpler for single instance)
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 3
What RDS MySQL instance size is appropriate for medium scale?

A) db.t3.micro (2 vCPU, 1GB RAM) - minimal cost, adequate for MVP
B) db.t3.small (2 vCPU, 2GB RAM) - balanced for medium scale
C) db.t3.medium (2 vCPU, 4GB RAM) - comfortable headroom
X) Other (please describe after [Answer]: tag below)

[Answer]: C

### Question 4
Should CloudWatch be used for centralized logging, or a simpler approach?

A) CloudWatch Logs - CloudWatch agent on EC2, log groups with 90-day retention
B) Simple file-based logging on EC2 with logrotate (no centralized logging for MVP)
X) Other (please describe after [Answer]: tag below)

[Answer]: A
