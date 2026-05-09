# 🚀 DOCKER & AWS DEPLOYMENT - QUICK START GUIDE

## Problem Summary
Your project is **5.1 GB** but AWS Lambda has a **500 MB limit**. The solution is to use **Docker containers** with AWS services that support larger deployments.

---

## ⚡ FASTEST SOLUTION (10 Minutes)

### Option A: Run Locally with Docker

```powershell
# 1. Install Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop

# 2. Navigate to project directory
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights

# 3. Build Docker image
docker build -t it-ops-dashboard:latest .

# 4. Run container
docker run -p 8000:8000 `
  -e DATABASE_URL="sqlite:///./data/it_ops_demo.db" `
  -e ENVIRONMENT=development `
  it-ops-dashboard:latest

# 5. Access in browser
# http://localhost:8000/docs
# http://localhost:8000/health
```

**Result:** Running API in 2 minutes ✅

---

## 🌐 CLOUD DEPLOYMENT (20 Minutes)

### Option B: Deploy to AWS App Runner (RECOMMENDED)

**Why App Runner?**
- ✅ No deployment complexity
- ✅ Supports up to 10GB containers
- ✅ Auto-scaling built-in
- ✅ HTTPS by default
- ✅ Cost: ~$30-50/month
- ✅ Simple 3-step deployment

### Prerequisites
1. **AWS Account** (Free tier eligible)
2. **AWS CLI** installed
3. **Docker** installed
4. **Git credentials** configured

### Step-by-Step Deployment

#### Step 1: Configure AWS CLI

```powershell
# Install AWS CLI (if not already installed)
choco install awscli  # If using Chocolatey
# OR download from: https://aws.amazon.com/cli/

# Configure AWS credentials
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Default region: us-east-1
# Default output format: json
```

#### Step 2: Run Deployment Script

```powershell
# Make script executable
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Run full deployment
.\deploy.ps1 -Action deploy-apprunner -Environment prod -AWSRegion us-east-1

# What this does:
# 1. Builds Docker image
# 2. Tests locally
# 3. Creates ECR repository
# 4. Pushes image to ECR
# 5. Deploys to App Runner
# 6. Provides public URL
```

**Output:**
```
✓ Docker image built successfully
✓ Local testing completed
✓ Logged into ECR
✓ Image pushed to ECR successfully
✓ App Runner service created
Your service is available at: https://xxxxx.apprunner.us-east-1.amazonaws.com
```

#### Step 3: Test Your Deployment

```powershell
# Test health endpoint
Invoke-WebRequest -Uri "https://xxxxx.apprunner.us-east-1.amazonaws.com/health"

# View API docs
# Open in browser: https://xxxxx.apprunner.us-east-1.amazonaws.com/docs
```

---

## 📦 DOCKER COMPOSE (For Local Development)

### Run Full Stack Locally

```powershell
# 1. Install Docker Desktop & Docker Compose

# 2. Start basic stack (API only)
docker-compose up

# 3. Start full stack with Ollama (GPU optional)
docker-compose --profile with-ollama up

# 4. Start full stack with PostgreSQL
docker-compose --profile with-postgres up

# 5. Start everything
docker-compose --profile with-ollama --profile with-postgres --profile with-cache up

# 6. Access services
# API: http://localhost:8000/docs
# Ollama: http://localhost:11434
# PostgreSQL: localhost:5432
# Redis: localhost:6379
```

---

## 🔧 DEPLOYMENT SCRIPT COMMANDS

```powershell
# Test locally without deploying
.\deploy.ps1 -Action test-local

# Just build Docker image
.\deploy.ps1 -Action build

# Just setup ECR
.\deploy.ps1 -Action setup-ecr

# Full deployment to App Runner
.\deploy.ps1 -Action deploy-apprunner -Environment prod

# Check deployment status
.\deploy.ps1 -Action status

# Show help
.\deploy.ps1 -Action help
```

---

## 📊 SIZE COMPARISON

### Before (5.1 GB)
```
Project Files:      5091.77 MB
  ├─ .venv/            ~500 MB  (Virtual environment)
  ├─ __pycache__/      ~200 MB  (Python cache)
  ├─ .git/             ~100 MB  (Git history)
  ├─ data/             ~100 MB  (Vector DB)
  └─ Others:          ~4190 MB  (Code, models, etc)
```

### After (Optimized for Docker)
```
Docker Image:       ~800 MB
  ├─ Python 3.13     ~200 MB
  ├─ FastAPI         ~100 MB
  ├─ Dependencies    ~200 MB
  ├─ App Code        ~50 MB
  └─ LLM Models      ~250 MB

Size reduction: 84% ✅
```

---

## 🚀 COMPLETE WORKFLOW

### Local Development
```powershell
# Terminal 1: Start services
docker-compose up

# Terminal 2: Develop code
code .

# Test endpoints
Invoke-WebRequest -Uri "http://localhost:8000/docs"

# Commit changes
git add .
git commit -m "feat: new feature"
git push
```

### Production Deployment
```powershell
# Step 1: Tag release
git tag v1.0.0
git push origin v1.0.0

# Step 2: Deploy to App Runner
.\deploy.ps1 -Action deploy-apprunner -Environment prod

# Step 3: Test production
Invoke-WebRequest -Uri "https://[YOUR-APPRUNNER-URL]/docs"

# Step 4: Monitor
aws apprunner list-services --region us-east-1
```

---

## 💰 COST ESTIMATE

### Development (Local Docker)
```
Docker Desktop:    Free
Docker Hub:        Free (public)
Total:             $0/month
```

### Production (AWS App Runner)
```
Compute:           $0.064 per vCPU-hour
Memory:            $0.0064 per GB-hour
Running 24/7:      ~$50/month (1 vCPU, 2GB)
Data Transfer:     $0.02/GB (first 1GB free)
Total:             ~$50-60/month
```

### Production (AWS ECS Fargate) - For Scale
```
Compute:           Similar to App Runner
Additional:        ALB ($16/month)
Auto-Scaling:      Included
Database (RDS):    $15-50/month
Storage (S3):      $0.023/GB/month
Total:             ~$80-150/month for HA setup
```

---

## 🐛 TROUBLESHOOTING

### Docker Build Fails
```powershell
# Clear Docker cache
docker system prune -a

# Rebuild without cache
docker build --no-cache -t it-ops-dashboard:latest .

# Check Docker resources
docker stats
```

### Container Won't Start
```powershell
# Check logs
docker logs <container-id>

# Run with interactive shell
docker run -it --entrypoint /bin/bash it-ops-dashboard:latest

# Test health endpoint
docker exec <container-id> curl http://localhost:8000/health
```

### ECR Push Fails
```powershell
# Re-login to ECR
aws ecr get-login-password --region us-east-1 | `
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Verify ECR repository
aws ecr describe-repositories --region us-east-1

# Check image tag
docker images | grep it-ops-dashboard
```

### App Runner Deployment Fails
```powershell
# Check service status
aws apprunner describe-service --service-arn <arn> --region us-east-1

# View deployment logs
aws apprunner list-services --region us-east-1

# Check IAM permissions
aws iam get-user
```

---

## 📝 NEXT STEPS

### Immediate (Today)
- [ ] Install Docker Desktop
- [ ] Run `docker-compose up` locally
- [ ] Test API at http://localhost:8000/docs
- [ ] Commit Dockerfile changes to GitHub

### This Week
- [ ] Get AWS credentials
- [ ] Configure AWS CLI
- [ ] Deploy to App Runner
- [ ] Test production endpoint

### Future
- [ ] Setup CI/CD pipeline
- [ ] Add GitHub Actions
- [ ] Setup monitoring
- [ ] Scale to ECS if needed

---

## 📚 USEFUL LINKS

**Docker:**
- Docker Docs: https://docs.docker.com/
- Docker Desktop: https://www.docker.com/products/docker-desktop
- Docker Hub: https://hub.docker.com

**AWS:**
- AWS App Runner: https://docs.aws.amazon.com/apprunner/
- AWS ECR: https://docs.aws.amazon.com/ecr/
- AWS ECS: https://docs.aws.amazon.com/ecs/
- AWS Console: https://console.aws.amazon.com

**Your Project:**
- GitHub: https://github.com/Veeragowriprasath132/it-ops-dashboard
- Documentation: See AWS_DEPLOYMENT_SOLUTIONS.md
- Deployment Script: deploy.ps1

---

## ✅ SUCCESS CHECKLIST

### Docker Setup
- [ ] Docker Desktop installed
- [ ] Docker image builds successfully
- [ ] Container runs locally
- [ ] Health check passes

### AWS Setup
- [ ] AWS account created
- [ ] AWS CLI configured
- [ ] IAM credentials setup
- [ ] ECR repository ready

### Deployment
- [ ] Image pushed to ECR
- [ ] App Runner service created
- [ ] Public URL obtained
- [ ] API endpoints accessible
- [ ] Production monitoring setup

---

## 🎯 KEY TAKEAWAYS

1. **Lambda won't work** → Use Docker container services
2. **App Runner is easiest** → 3 steps, handles everything
3. **Docker reduces size** → 5GB → 800MB ✅
4. **Cost is reasonable** → ~$50/month for production
5. **GitHub integration works** → Push to GitHub, then deploy

---

**Ready to deploy? Run:** `.\deploy.ps1 -Action deploy-apprunner -Environment prod`

For detailed AWS setup, see `AWS_DEPLOYMENT_SOLUTIONS.md`
