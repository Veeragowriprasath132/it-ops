# 🚀 AWS DEPLOYMENT OPTIMIZATION GUIDE

**Solutions to deploy IT Ops Dashboard beyond Lambda's 500MB limit**

---

## PROBLEM ANALYSIS

**Current Bundle Size:** 5091.77 MB (5.1 GB)  
**Lambda Ephemeral Storage Limit:** 500 MB  
**Gap:** 4591.77 MB over limit ❌

### Why It's So Large?

```
Breakdown of large files:
├─ .venv/ (Virtual environment)       - ~500MB ❌ REMOVE
├─ __pycache__/ (Python cache)        - ~200MB ❌ REMOVE
├─ .git/ (Git history)                - ~100MB ❌ EXCLUDE
├─ data/vector_db/ (Vector database)  - ~50MB  ⚠️  OPTIMIZE
├─ *.db files (Database)              - ~100MB ⚠️  OPTIMIZE
└─ node_modules/ (if Node)            - ~300MB ❌ REMOVE
```

---

## SOLUTION 1: AWS LAMBDA LAYER + S3 (RECOMMENDED FOR DEMO)

### Architecture
```
┌─────────────────────────────────────┐
│   API Gateway (Entry Point)         │
└────────────┬────────────────────────┘
             │
┌────────────▼────────────────────────┐
│   AWS Lambda (Code Only - 50MB)     │
│   ├─ app/routers/                   │
│   ├─ app/services/                  │
│   └─ app/main.py                    │
└────────────┬────────────────────────┘
             │
┌────────────▼────────────────────────┐
│   Lambda Layers (Dependencies)      │
│   ├─ Layer 1: Python packages (100MB) │
│   └─ Layer 2: ML models (200MB)     │
└────────────┬────────────────────────┘
             │
┌────────────▼────────────────────────┐
│   S3 (Data & Models)                │
│   ├─ vector_db/ (Chroma DB)        │
│   ├─ Documents/                     │
│   └─ *.db files                     │
└─────────────────────────────────────┘
```

---

## SOLUTION 2: AWS ECS/FARGATE (BEST FOR PRODUCTION)

**Recommended for large applications (5GB+)**

```
┌──────────────────────────────────────────┐
│   AWS Application Load Balancer (ALB)    │
└────────────┬─────────────────────────────┘
             │
┌────────────▼──────────────────────────────┐
│   AWS ECS Fargate Cluster                 │
│   ├─ Task 1: FastAPI Container (2GB)     │
│   ├─ Task 2: FastAPI Container (2GB)     │
│   └─ Task 3: FastAPI Container (1GB)     │
└────────────┬──────────────────────────────┘
             │
┌────────────▼──────────────────────────────┐
│   AWS RDS (Database)                      │
│   └─ SQL Server / PostgreSQL              │
│                                           │
│   AWS S3 (Storage)                        │
│   └─ Documents & Vector DB                │
│                                           │
│   AWS ElastiCache (Redis)                 │
│   └─ Caching & Session Management         │
└──────────────────────────────────────────┘
```

---

## SOLUTION 3: LIGHTWEIGHT LAMBDA DEPLOYMENT

### Step 1: Optimize Project Size

Create `.gitignore-deploy`:
```
# Exclude from deployment
__pycache__/
*.pyc
.pytest_cache/
.venv/
venv/
env/
.egg-info/
dist/
build/
*.egg
.DS_Store
.env
data/vector_db/
*.db
.git/
.github/
tests/
docs/
node_modules/
.vscode/
.idea/
```

### Step 2: Create Lightweight Package

```bash
# Clean up
Remove-Item -Path ".venv" -Recurse -Force
Remove-Item -Path "__pycache__" -Recurse -Force
Remove-Item -Path "data/vector_db" -Recurse -Force
Remove-Item -Path ".git" -Recurse -Force
```

### Step 3: Create Deployment Package

```powershell
# Create deployment directory
mkdir lambda-deployment
cd lambda-deployment

# Copy only essential files
Copy-Item -Path "..\app" -Destination "." -Recurse
Copy-Item -Path "..\requirements.txt" -Destination "."
Copy-Item -Path "..\LAMBDA_HANDLER.py" -Destination "."

# Install minimal dependencies
pip install -r requirements.txt -t ./lib/

# Create ZIP
Compress-Archive -Path "app", "lib", "LAMBDA_HANDLER.py" -DestinationPath "lambda-function.zip"

# Check size
(Get-Item "lambda-function.zip").Length / 1MB
```

---

## SOLUTION 4: AWS SERVERLESS APPLICATION MODEL (SAM)

### Create `template.yaml`:

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2010-05-11

Description: IT Ops Dashboard - Serverless Deployment

Globals:
  Function:
    Timeout: 60
    MemorySize: 3008
    EphemeralStorage:
      Size: 10240  # 10GB (max for Lambda)

Resources:
  # Lambda Function
  ITOpsDashboardFunction:
    Type: AWS::Serverless::Function
    Properties:
      Handler: app.main.handler
      Runtime: python3.13
      Policies:
        - S3CrudPolicy:
            BucketName: !Ref DataBucket
        - RDSCrudPolicy:
            DBClusterName: !Ref DatabaseCluster
      Environment:
        Variables:
          S3_BUCKET: !Ref DataBucket
          DATABASE_URL: !GetAtt DatabaseCluster.Endpoint.Address
      Layers:
        - !Ref DependenciesLayer

  # Lambda Layer for Dependencies
  DependenciesLayer:
    Type: AWS::Lambda::LayerVersion
    Properties:
      Description: Python dependencies for IT Ops Dashboard
      Content:
        S3Bucket: !Ref LayerBucket
        S3Key: python-dependencies.zip
      CompatibleRuntimes:
        - python3.13

  # S3 Bucket for Data
  DataBucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: !Sub 'it-ops-dashboard-data-${AWS::AccountId}'
      VersioningConfiguration:
        Status: Enabled

  # RDS Database
  DatabaseCluster:
    Type: AWS::RDS::DBCluster
    Properties:
      Engine: aurora-postgresql
      EngineVersion: '14.6'
      MasterUsername: admin
      MasterUserPassword: !Sub '{{resolve:secretsmanager:ITOpsDashboard:SecretString:password}}'
      DatabaseName: it_ops_db
      StorageEncrypted: true

  # API Gateway
  APIGateway:
    Type: AWS::ApiGatewayV2::Api
    Properties:
      Name: it-ops-dashboard-api
      ProtocolType: HTTP
      Target: !Sub 'arn:aws:apigatewayv2:${AWS::Region}:lambda:path/2015-03-31/functions/${ITOpsDashboardFunction.Arn}/invocations'

Outputs:
  APIEndpoint:
    Description: API Gateway endpoint URL
    Value: !Sub 'https://${APIGateway}.execute-api.${AWS::Region}.amazonaws.com'
```

---

## RECOMMENDED: SOLUTION 5 - AWS ECS FARGATE (PRODUCTION)

### Why ECS Fargate?
✅ No size limitations (up to 200GB per task)  
✅ Better for complex applications  
✅ Full control over environment  
✅ Can use GPU if needed  
✅ Better for machine learning workloads  

### Step 1: Create Docker Image

Create `Dockerfile`:
```dockerfile
FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app/ ./app/
COPY web/ ./web/

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Step 2: Build and Push to ECR

```powershell
# Create ECR repository
$region = "us-east-1"
$accountId = "123456789"
aws ecr create-repository --repository-name it-ops-dashboard --region $region

# Build Docker image
docker build -t it-ops-dashboard:latest .

# Tag for ECR
docker tag it-ops-dashboard:latest $accountId.dkr.ecr.$region.amazonaws.com/it-ops-dashboard:latest

# Login to ECR
aws ecr get-login-password --region $region | docker login --username AWS --password-stdin $accountId.dkr.ecr.$region.amazonaws.com

# Push to ECR
docker push $accountId.dkr.ecr.$region.amazonaws.com/it-ops-dashboard:latest
```

### Step 3: Deploy to ECS Fargate

```powershell
# Create ECS cluster
aws ecs create-cluster --cluster-name it-ops-dashboard --region $region

# Register task definition
aws ecs register-task-definition `
  --family it-ops-dashboard `
  --network-mode awsvpc `
  --requires-compatibilities FARGATE `
  --cpu 2048 `
  --memory 4096 `
  --container-definitions file://container-definition.json

# Create service
aws ecs create-service `
  --cluster it-ops-dashboard `
  --service-name it-ops-api `
  --task-definition it-ops-dashboard `
  --desired-count 2 `
  --launch-type FARGATE `
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

---

## QUICK COMPARISON TABLE

| Solution | Size Limit | Cost | Complexity | Best For |
|----------|-----------|------|-----------|----------|
| **Lambda** | 500MB ephemeral | $0.20/M requests | Low | Simple APIs |
| **Lambda + Layers** | 10GB | $0.20/M requests | Medium | Medium apps |
| **ECS Fargate** | 200GB | $0.04/hour + | Medium | Large apps |
| **EC2** | Unlimited | $0.01/hour | High | Custom needs |
| **App Runner** | 10GB | $0.07/hour | Low | Containers |

---

## IMMEDIATE FIX: USE AWS APP RUNNER

**Easiest solution for your project:**

### Step 1: Create Container

```powershell
# Create Dockerfile (see above)

# Build and push to ECR (see above)
```

### Step 2: Deploy with App Runner

```powershell
# Using AWS CLI
aws apprunner create-service `
  --service-name it-ops-dashboard `
  --source-configuration RepositoryType=ECR,ImageRepository=@{ImageIdentifier="$ECR_URI:latest",ImageRepositoryType="ECR"} `
  --instance-configuration Cpu=2,Memory=4096 `
  --auto-deployments-enabled

# Get service URL
aws apprunner describe-service --service-arn arn:aws:apprunner:region:account:service/it-ops-dashboard
```

**Benefits:**
✅ No 500MB limit  
✅ Auto-scaling  
✅ HTTPS included  
✅ Simple deployment  
✅ ~$30-50/month  

---

## RECOMMENDED DEPLOYMENT PATH

### For Demo (Quick):
1. Use **AWS App Runner** (5 minutes)
2. Push Docker image to ECR
3. Create App Runner service
4. Get public URL

### For Production:
1. Use **AWS ECS Fargate** (Production-grade)
2. Setup **RDS** for database
3. Setup **S3** for data/vectors
4. Use **Application Load Balancer**
5. Enable **Auto-scaling**
6. Setup **CloudWatch** monitoring

### Cost Comparison:
```
Lambda (with size limit):      Not suitable (>500MB)
App Runner:                    $30-50/month
ECS Fargate:                   $50-150/month
EC2 (Reserved Instance):       $20-40/month
```

---

## IMMEDIATE ACTION: DOCKER DEPLOYMENT

**Most cost-effective solution:**

```powershell
# Step 1: Install Docker Desktop
# https://www.docker.com/products/docker-desktop

# Step 2: Create Dockerfile (provided above)

# Step 3: Build locally
docker build -t it-ops-dashboard:latest .

# Step 4: Run locally to test
docker run -p 8000:8000 -e DATABASE_URL="sqlite:///demo.db" it-ops-dashboard:latest

# Step 5: Access
# http://localhost:8000/docs

# Step 6: Deploy to AWS App Runner or ECS
```

---

## SUMMARY

| Issue | Solution | Time | Cost |
|-------|----------|------|------|
| Bundle too large for Lambda | Use **App Runner** or **ECS** | 10 min | $30/mo |
| Need quick demo | Use **Docker locally** | 5 min | $0 |
| Production deployment | Use **ECS Fargate** | 30 min | $80/mo |
| Need auto-scaling | Use **App Runner or ECS** | 20 min | $50+/mo |

**Recommendation: Start with App Runner, migrate to ECS if needed.**

---

## NEXT STEPS

1. Choose deployment solution above
2. Create Dockerfile
3. Build and test locally
4. Push to ECR
5. Deploy to selected service
6. Test endpoints
7. Share public URL

Need help with specific deployment? Let me know which solution you want to implement!

