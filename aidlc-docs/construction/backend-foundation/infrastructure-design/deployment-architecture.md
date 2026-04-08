# Deployment Architecture - Unit 1: Backend Foundation

## Architecture Diagram

```
                          Internet
                             |
                             v
                    +------------------+
                    |   Route 53       |
                    |   (DNS)          |
                    +------------------+
                             |
                             v
+----------------------------------------------------------------+
|                        VPC 10.0.0.0/16                         |
|                                                                |
|  +----------------------------------------------------------+  |
|  |              Public Subnets                               |  |
|  |                                                          |  |
|  |  +--------------------+    +--------------------+        |  |
|  |  | public-a           |    | public-b           |        |  |
|  |  | 10.0.1.0/24        |    | 10.0.2.0/24        |        |  |
|  |  |                    |    |                    |        |  |
|  |  |  +------------+   |    |  +------------+   |        |  |
|  |  |  | NAT GW     |   |    |  |            |   |        |  |
|  |  |  +------------+   |    |  +------------+   |        |  |
|  |  +--------------------+    +--------------------+        |  |
|  |           |                         |                     |  |
|  |  +----------------------------------------------+        |  |
|  |  |        ALB (Internet-facing)                  |        |  |
|  |  |        HTTPS:443 -> TG:8000                   |        |  |
|  |  |        HTTP:80 -> Redirect HTTPS              |        |  |
|  |  |        ACM TLS Certificate                    |        |  |
|  |  |        Access Logs -> S3                      |        |  |
|  |  +----------------------------------------------+        |  |
|  +----------------------------------------------------------+  |
|                             |                                   |
|  +----------------------------------------------------------+  |
|  |              Private App Subnet                           |  |
|  |                                                          |  |
|  |  +--------------------+                                  |  |
|  |  | private-app-a      |                                  |  |
|  |  | 10.0.10.0/24       |                                  |  |
|  |  |                    |                                  |  |
|  |  |  +--------------+ |                                  |  |
|  |  |  | EC2 t3.small | |                                  |  |
|  |  |  | nginx:8000   | |                                  |  |
|  |  |  | uvicorn:8080 | |                                  |  |
|  |  |  | CW Agent     | |                                  |  |
|  |  |  +--------------+ |                                  |  |
|  |  +--------------------+                                  |  |
|  +----------------------------------------------------------+  |
|                     |                |                           |
|  +----------------------------------------------------------+  |
|  |              Private DB Subnets                           |  |
|  |                                                          |  |
|  |  +--------------------+    +--------------------+        |  |
|  |  | private-db-a       |    | private-db-b       |        |  |
|  |  | 10.0.20.0/24       |    | 10.0.21.0/24       |        |  |
|  |  |                    |    |                    |        |  |
|  |  |  +--------------+ |    |                    |        |  |
|  |  |  | RDS MySQL    | |    | (Standby if        |        |  |
|  |  |  | db.t3.medium | |    |  Multi-AZ)         |        |  |
|  |  |  | Encrypted    | |    |                    |        |  |
|  |  |  | TLS Enforced | |    |                    |        |  |
|  |  |  +--------------+ |    +--------------------+        |  |
|  |  +--------------------+                                  |  |
|  +----------------------------------------------------------+  |
+----------------------------------------------------------------+

External Services:
  +--------------------+  +--------------------+  +--------------------+
  | S3                 |  | Secrets Manager    |  | CloudWatch Logs    |
  | Menu Images        |  | DB Creds           |  | /table-order/app   |
  | ALB Logs           |  | JWT Secret         |  | /table-order/nginx |
  | SSE-S3 Encrypted   |  |                    |  | 90-day retention   |
  +--------------------+  +--------------------+  +--------------------+
```

## Request Flow

### Customer/Admin HTTPS Request
```
Client Browser
  |
  | HTTPS (TLS 1.2+)
  v
ALB (public subnet)
  |
  | HTTP (port 8000)
  v
nginx (EC2, private subnet)
  |
  | HTTP (port 8080, localhost)
  v
uvicorn/FastAPI
  |
  | Middleware chain: Error Handler > Request ID > Logging > Headers > CORS
  | Dependencies: Auth > Store Isolation > Rate Limit
  v
Route Handler -> Service -> Repository
  |
  | TLS (MySQL protocol)
  v
RDS MySQL (private DB subnet)
```

### SSE Connection
```
Admin Browser
  |
  | HTTPS GET /api/stores/{id}/orders/stream
  v
ALB (keep-alive, no timeout)
  |
  v
nginx (proxy_buffering off, 24h timeout)
  |
  v
FastAPI SSE endpoint (StreamingResponse)
  |
  | EventBus subscription
  | Yields events as they arrive
  v
Long-lived connection until client disconnects
```

### S3 Image Upload
```
Admin Browser
  |
  | 1. POST /api/stores/{id}/menu/upload-url
  v
FastAPI -> S3 generate_presigned_url()
  |
  | 2. Return { upload_url, image_url }
  v
Admin Browser
  |
  | 3. PUT image to upload_url (direct to S3)
  v
S3 Bucket (encrypted, private)
  |
  | 4. Admin creates menu item with image_url
  v
Done
```

## Deployment Process

### Initial Setup
```
1. Provision VPC, subnets, IGW, NAT GW
2. Create security groups (sg-alb, sg-app, sg-db)
3. Create RDS MySQL instance in private-db subnet
4. Create S3 buckets (images, ALB logs)
5. Create Secrets Manager entries (db-credentials, jwt-secret)
6. Create IAM role (table-order-app-role)
7. Request ACM certificate
8. Create ALB with HTTPS listener
9. Launch EC2 in private-app subnet with IAM role
10. Install Python 3.12, nginx, CloudWatch agent on EC2
11. Deploy application code, run Alembic migrations
12. Register EC2 in ALB target group
13. Configure Route 53 DNS
```

### Application Update Process
```
1. SSH to EC2 (via Session Manager or bastion)
2. Pull latest code
3. Activate virtualenv
4. pip install -r requirements.txt
5. alembic upgrade head
6. sudo systemctl restart table-order
7. Verify health check: curl http://localhost:8080/health
```

## Cost Estimate (Monthly, ap-northeast-2)

| Service | Specification | Estimated Cost |
|---------|--------------|----------------|
| EC2 | t3.small, on-demand | ~$20 |
| RDS | db.t3.medium, single-AZ | ~$55 |
| ALB | 1 ALB + LCU | ~$25 |
| S3 | <1GB images + logs | ~$1 |
| NAT Gateway | 1 NAT GW + data | ~$35 |
| Secrets Manager | 2 secrets | ~$1 |
| CloudWatch | 2 log groups | ~$5 |
| **Total** | | **~$142/month** |
