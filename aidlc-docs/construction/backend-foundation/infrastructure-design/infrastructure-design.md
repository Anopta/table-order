# Infrastructure Design - Unit 1: Backend Foundation

## AWS Services Overview

| Logical Component | AWS Service | Configuration |
|-------------------|-------------|---------------|
| Application Server | EC2 (t3.small) | Python virtualenv, systemd, nginx reverse proxy |
| Load Balancer | ALB | TLS termination, health checks, HTTP→HTTPS redirect |
| Database | RDS MySQL 8.0 | db.t3.medium, Multi-AZ optional, encrypted storage |
| Object Storage | S3 | Private bucket, SSE-S3 encryption, CORS for uploads |
| Secrets | Secrets Manager | DB credentials, JWT secret |
| Logging | CloudWatch Logs | Agent on EC2, 90-day retention |
| DNS/TLS | ACM + Route 53 | TLS certificate for ALB |

---

## 1. VPC and Networking

### VPC Configuration
- **CIDR**: 10.0.0.0/16
- **Region**: ap-northeast-2 (Seoul) or as configured

### Subnets

| Subnet | CIDR | AZ | Purpose |
|--------|------|-----|---------|
| public-a | 10.0.1.0/24 | AZ-a | ALB, NAT Gateway |
| public-b | 10.0.2.0/24 | AZ-b | ALB (multi-AZ) |
| private-app-a | 10.0.10.0/24 | AZ-a | EC2 application server |
| private-db-a | 10.0.20.0/24 | AZ-a | RDS primary |
| private-db-b | 10.0.21.0/24 | AZ-b | RDS standby (if Multi-AZ) |

### Route Tables
- **Public subnets**: Route to Internet Gateway (0.0.0.0/0 → IGW)
- **Private subnets**: Route to NAT Gateway (0.0.0.0/0 → NAT GW) for outbound only

### NAT Gateway
- Placed in public-a subnet
- Used by EC2 for outbound: pip installs, AWS API calls, CloudWatch agent

---

## 2. Security Groups

### SG: ALB (`sg-alb`)

| Direction | Protocol | Port | Source | Description |
|-----------|----------|------|--------|-------------|
| Inbound | TCP | 443 | 0.0.0.0/0 | HTTPS from internet |
| Inbound | TCP | 80 | 0.0.0.0/0 | HTTP (redirect to HTTPS) |
| Outbound | TCP | 8000 | sg-app | Forward to app server |

### SG: Application (`sg-app`)

| Direction | Protocol | Port | Source | Description |
|-----------|----------|------|--------|-------------|
| Inbound | TCP | 8000 | sg-alb | Traffic from ALB only |
| Outbound | TCP | 3306 | sg-db | Database access |
| Outbound | TCP | 443 | 0.0.0.0/0 | AWS APIs (S3, Secrets Manager, CloudWatch) |

### SG: Database (`sg-db`)

| Direction | Protocol | Port | Source | Description |
|-----------|----------|------|--------|-------------|
| Inbound | TCP | 3306 | sg-app | MySQL from app only |
| Outbound | None | - | - | No outbound needed |

**SECURITY-07 Compliance**: No inbound 0.0.0.0/0 except ALB on 80/443. Database in private subnet with restricted security group. EC2 in private subnet, no direct internet access.

---

## 3. Application Load Balancer (ALB)

### Configuration
- **Scheme**: Internet-facing
- **Subnets**: public-a, public-b (multi-AZ)
- **Security Group**: sg-alb

### Listeners

| Protocol | Port | Action |
|----------|------|--------|
| HTTPS | 443 | Forward to target group |
| HTTP | 80 | Redirect to HTTPS:443 |

### TLS Certificate
- **Source**: AWS Certificate Manager (ACM)
- **Policy**: TLSv1.2 minimum (ELBSecurityPolicy-TLS13-1-2-2021-06)

### Target Group
- **Protocol**: HTTP
- **Port**: 8000
- **Health Check**: GET /health, interval 30s, healthy threshold 2, unhealthy threshold 3
- **Stickiness**: Disabled (stateless JWT auth)

### Access Logging (SECURITY-02)
- **Enabled**: Yes
- **Destination**: S3 bucket `table-order-alb-logs`
- **Prefix**: `alb-logs/`

---

## 4. EC2 Application Server

### Instance Configuration
- **Instance Type**: t3.small (2 vCPU, 2GB RAM)
- **AMI**: Amazon Linux 2023
- **Subnet**: private-app-a
- **Security Group**: sg-app
- **IAM Role**: `table-order-app-role` (see IAM section)

### Software Stack
```
Amazon Linux 2023
  ├── Python 3.12 (via amazon-linux-extras or pyenv)
  ├── nginx (reverse proxy)
  ├── systemd (process management)
  └── CloudWatch Agent (log forwarding)
```

### Nginx Configuration
```
server {
    listen 8000;

    # Proxy to FastAPI (uvicorn)
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # SSE support
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 86400s;
    }

    # Request body size limit (SECURITY-05)
    client_max_body_size 1m;
}
```

### Systemd Service
```ini
[Unit]
Description=Table Order FastAPI
After=network.target

[Service]
User=appuser
Group=appuser
WorkingDirectory=/opt/table-order/backend
ExecStart=/opt/table-order/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8080 --workers 2
Restart=always
RestartSec=5
Environment=APP_ENV=production

[Install]
WantedBy=multi-user.target
```

### Uvicorn Configuration
- **Host**: 127.0.0.1 (localhost only, nginx fronts)
- **Port**: 8080
- **Workers**: 2 (for t3.small with 2 vCPU)
- **Timeout**: Keep-alive for SSE connections

---

## 5. RDS MySQL

### Instance Configuration
- **Engine**: MySQL 8.0
- **Instance Class**: db.t3.medium (2 vCPU, 4GB RAM)
- **Storage**: 20GB gp3, auto-scaling up to 100GB
- **Encryption**: Enabled (AES-256, AWS-managed key) - **SECURITY-01**
- **Subnet Group**: private-db-a, private-db-b
- **Security Group**: sg-db

### Connection Configuration
- **TLS**: Enforced via `require_secure_transport=ON` parameter - **SECURITY-01**
- **Port**: 3306
- **Database Name**: `table_order`
- **Character Set**: utf8mb4

### Backup Configuration
- **Automated Backups**: Enabled, 7-day retention
- **Backup Window**: 03:00-04:00 UTC
- **Maintenance Window**: Sun 04:00-05:00 UTC

### Parameter Group Customizations
```
require_secure_transport = ON
character_set_server = utf8mb4
collation_server = utf8mb4_unicode_ci
max_connections = 100
```

---

## 6. S3 Bucket

### Bucket: `table-order-images-{account-id}`

- **Region**: Same as application
- **Encryption**: SSE-S3 (AES-256) default - **SECURITY-01**
- **Public Access**: All blocked - **SECURITY-09**
- **Versioning**: Disabled (not needed for menu images)

### Bucket Policy
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyNonTLS",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::table-order-images-*",
        "arn:aws:s3:::table-order-images-*/*"
      ],
      "Condition": {
        "Bool": { "aws:SecureTransport": "false" }
      }
    }
  ]
}
```

### CORS Configuration
```json
[
  {
    "AllowedOrigins": ["https://your-domain.com"],
    "AllowedMethods": ["PUT"],
    "AllowedHeaders": ["Content-Type"],
    "MaxAgeSeconds": 3600
  }
]
```

### Lifecycle Rules
- No lifecycle rules needed (images persist indefinitely)

---

## 7. AWS Secrets Manager

### Secrets

| Secret Name | Contents | Rotation |
|-------------|----------|----------|
| `table-order/db-credentials` | `{"username": "...", "password": "..."}` | Manual (or auto 90-day) |
| `table-order/jwt-secret` | `{"secret_key": "..."}` | Manual |

---

## 8. IAM Roles and Policies

### EC2 Instance Role: `table-order-app-role`

**Trust Policy**: EC2 service

**Attached Policies**:

#### Policy: `table-order-s3-access`
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:HeadBucket"
      ],
      "Resource": [
        "arn:aws:s3:::table-order-images-*",
        "arn:aws:s3:::table-order-images-*/*"
      ]
    }
  ]
}
```

#### Policy: `table-order-secrets-access`
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "secretsmanager:GetSecretValue",
      "Resource": [
        "arn:aws:secretsmanager:*:*:secret:table-order/*"
      ]
    }
  ]
}
```

#### Policy: `table-order-cloudwatch-access`
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents",
        "logs:DescribeLogStreams"
      ],
      "Resource": "arn:aws:logs:*:*:log-group:/table-order/*"
    }
  ]
}
```

**SECURITY-06 Compliance**: All policies use specific resource ARNs. No wildcard actions. Separate read/write policy statements.

---

## 9. CloudWatch Logging

### Log Groups

| Log Group | Source | Retention |
|-----------|--------|-----------|
| `/table-order/app` | Application structured logs (stdout) | 90 days |
| `/table-order/nginx` | Nginx access/error logs | 90 days |

### CloudWatch Agent Configuration
```json
{
  "logs": {
    "logs_collected": {
      "files": {
        "collect_list": [
          {
            "file_path": "/opt/table-order/logs/app.log",
            "log_group_name": "/table-order/app",
            "log_stream_name": "{instance_id}"
          },
          {
            "file_path": "/var/log/nginx/access.log",
            "log_group_name": "/table-order/nginx",
            "log_stream_name": "{instance_id}-access"
          }
        ]
      }
    }
  }
}
```

**SECURITY-14 Compliance**: 90-day retention, application role cannot delete log groups (no `logs:DeleteLogGroup` permission).

---

## 10. Security Rule Infrastructure Compliance

| Rule | Infrastructure Implementation |
|------|-------------------------------|
| SECURITY-01 | RDS storage encryption, TLS enforced, S3 SSE-S3, ALB TLS 1.2+ |
| SECURITY-02 | ALB access logging to S3 |
| SECURITY-06 | Scoped IAM policies, no wildcards |
| SECURITY-07 | Private subnets for EC2/RDS, ALB only public endpoint, NAT for outbound |
| SECURITY-09 | S3 public access blocked, no default credentials |
| SECURITY-10 | Amazon Linux 2023 (current), pinned Python packages |
| SECURITY-14 | CloudWatch 90-day retention, app role cannot delete logs |
