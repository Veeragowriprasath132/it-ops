# AWS Deployment Script for IT Ops Dashboard

param(
    [string]$Action = "help",
    [string]$Environment = "dev",
    [string]$AWSRegion = "us-east-1",
    [string]$DockerImage = "it-ops-dashboard",
    [string]$ContainerRegistry = "ECR"  # ECR or DockerHub
)

# Color output for better visibility
function Write-Success {
    Write-Host "[✓] $args" -ForegroundColor Green
}

function Write-Error-Custom {
    Write-Host "[✗] $args" -ForegroundColor Red
}

function Write-Info {
    Write-Host "[ℹ] $args" -ForegroundColor Cyan
}

function Write-Section {
    Write-Host "`n═══════════════════════════════════════" -ForegroundColor Yellow
    Write-Host $args -ForegroundColor Yellow
    Write-Host "═══════════════════════════════════════`n" -ForegroundColor Yellow
}

# Check prerequisites
function Test-Prerequisites {
    Write-Section "Testing Prerequisites"
    
    $prerequisites = @("docker", "git", "aws")
    $missing = @()
    
    foreach ($tool in $prerequisites) {
        try {
            if ($tool -eq "aws") {
                $result = aws --version 2>$null
                Write-Success "AWS CLI is installed"
            } elseif ($tool -eq "docker") {
                $result = docker --version 2>$null
                Write-Success "Docker is installed"
            } elseif ($tool -eq "git") {
                $result = git --version 2>$null
                Write-Success "Git is installed"
            }
        } catch {
            $missing += $tool
            Write-Error-Custom "$tool is not installed"
        }
    }
    
    if ($missing.Count -gt 0) {
        Write-Error-Custom "Missing: $($missing -join ', ')"
        Write-Info "Please install missing tools before proceeding"
        exit 1
    }
}

# Build Docker image locally
function Build-Docker {
    Write-Section "Building Docker Image"
    
    Write-Info "Building image: $DockerImage"
    
    try {
        docker build -t "$DockerImage`:latest" `
                     -t "$DockerImage`:$(Get-Date -Format 'yyyyMMdd-HHmmss')" `
                     .
        Write-Success "Docker image built successfully"
    } catch {
        Write-Error-Custom "Failed to build Docker image: $_"
        exit 1
    }
}

# Test Docker image locally
function Test-Docker {
    Write-Section "Testing Docker Image Locally"
    
    Write-Info "Starting container for testing..."
    
    try {
        # Run container with health check
        $containerId = docker run -d `
                               -p 8000:8000 `
                               -e "DATABASE_URL=sqlite:///./data/test.db" `
                               -e "ENVIRONMENT=test" `
                               "$DockerImage`:latest"
        
        Write-Info "Container started: $containerId"
        Write-Info "Waiting for health check..."
        
        # Wait for health check
        Start-Sleep -Seconds 10
        
        # Test health endpoint
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -ErrorAction Stop
            Write-Success "Health check passed: $($response.StatusCode)"
        } catch {
            Write-Error-Custom "Health check failed"
            docker logs $containerId
            docker stop $containerId
            docker rm $containerId
            exit 1
        }
        
        # Stop test container
        docker stop $containerId
        docker rm $containerId
        Write-Success "Container test passed"
    } catch {
        Write-Error-Custom "Docker test failed: $_"
        exit 1
    }
}

# Setup AWS ECR
function Setup-ECR {
    Write-Section "Setting Up AWS ECR"
    
    Write-Info "AWS Region: $AWSRegion"
    
    try {
        # Get AWS account ID
        $accountId = aws sts get-caller-identity --query Account --output text
        Write-Success "AWS Account ID: $accountId"
        
        # Create ECR repository
        Write-Info "Creating ECR repository: $DockerImage"
        
        try {
            aws ecr create-repository `
                --repository-name $DockerImage `
                --region $AWSRegion 2>$null
            Write-Success "ECR repository created"
        } catch {
            if ($_ -match "RepositoryAlreadyExistsException") {
                Write-Success "ECR repository already exists"
            } else {
                throw $_
            }
        }
        
        # Login to ECR
        Write-Info "Logging into ECR..."
        aws ecr get-login-password --region $AWSRegion | `
            docker login --username AWS --password-stdin "$accountId.dkr.ecr.$AWSRegion.amazonaws.com"
        
        Write-Success "Logged into ECR"
        
        return @{
            AccountId = $accountId
            Repository = "$accountId.dkr.ecr.$AWSRegion.amazonaws.com/$DockerImage"
        }
    } catch {
        Write-Error-Custom "Failed to setup ECR: $_"
        exit 1
    }
}

# Push image to ECR
function Push-To-ECR {
    param(
        [string]$Repository
    )
    
    Write-Section "Pushing Image to ECR"
    
    try {
        # Tag image for ECR
        Write-Info "Tagging image for ECR: $Repository"
        docker tag "$DockerImage`:latest" "$Repository`:latest"
        
        # Push to ECR
        Write-Info "Pushing image to ECR..."
        docker push "$Repository`:latest"
        
        Write-Success "Image pushed to ECR successfully"
        return $Repository
    } catch {
        Write-Error-Custom "Failed to push image to ECR: $_"
        exit 1
    }
}

# Deploy to App Runner
function Deploy-To-AppRunner {
    param(
        [string]$ImageRepository
    )
    
    Write-Section "Deploying to AWS App Runner"
    
    try {
        $serviceName = "$DockerImage-$Environment"
        
        Write-Info "Service Name: $serviceName"
        Write-Info "Image Repository: $ImageRepository"
        
        # Create or update App Runner service
        Write-Info "Creating App Runner service..."
        
        $sourceConfig = @{
            ImageRepository = @{
                ImageIdentifier = "$ImageRepository`:latest"
                ImageRepositoryType = "ECR"
                ImageConfiguration = @{
                    Port = "8000"
                    RuntimeEnvironmentVariables = @{
                        "ENVIRONMENT" = $Environment
                        "LOG_LEVEL" = "INFO"
                    }
                }
            }
            AutoDeploymentsEnabled = $true
        }
        
        $instanceConfig = @{
            Cpu = "1 vCPU"
            Memory = "2 GB"
        }
        
        # Convert to JSON for CLI
        $sourceConfigJson = $sourceConfig | ConvertTo-Json -Compress
        $instanceConfigJson = $instanceConfig | ConvertTo-Json -Compress
        
        try {
            $output = aws apprunner create-service `
                --service-name $serviceName `
                --source-configuration $sourceConfigJson `
                --instance-configuration $instanceConfigJson `
                --region $AWSRegion `
                --output json
            
            $serviceArn = ($output | ConvertFrom-Json).Service.ServiceArn
            Write-Success "App Runner service created: $serviceArn"
        } catch {
            if ($_ -match "ServiceAlreadyExistsException") {
                Write-Success "Service already exists, updating..."
                
                aws apprunner update-service `
                    --service-arn $serviceArn `
                    --source-configuration $sourceConfigJson `
                    --region $AWSRegion
            } else {
                throw $_
            }
        }
        
        Write-Info "Waiting for service to be ready..."
        Start-Sleep -Seconds 30
        
        # Get service details
        $serviceDetails = aws apprunner describe-service `
            --service-arn $serviceArn `
            --region $AWSRegion `
            --output json | ConvertFrom-Json
        
        $serviceUrl = $serviceDetails.Service.ServiceUrl
        Write-Success "Service URL: $serviceUrl"
        
        return $serviceUrl
    } catch {
        Write-Error-Custom "Failed to deploy to App Runner: $_"
        exit 1
    }
}

# Deploy to ECS Fargate
function Deploy-To-ECS {
    param(
        [string]$ImageUri
    )
    
    Write-Section "Deploying to AWS ECS Fargate"
    
    Write-Info "This deployment requires pre-configured ECS cluster and VPC"
    Write-Info "Image URI: $ImageUri"
    
    Write-Error-Custom "ECS deployment requires manual configuration"
    Write-Info "See AWS_DEPLOYMENT_SOLUTIONS.md for detailed ECS setup"
}

# Get deployment status
function Get-DeploymentStatus {
    Write-Section "Deployment Status"
    
    try {
        $services = aws apprunner list-services --region $AWSRegion --output json | ConvertFrom-Json
        
        if ($services.ServiceSummaryList.Count -eq 0) {
            Write-Info "No App Runner services found"
            return
        }
        
        foreach ($service in $services.ServiceSummaryList) {
            Write-Info "Service: $($service.ServiceName)"
            Write-Info "  Status: $($service.Status)"
            Write-Info "  URL: $($service.ServiceUrl)"
            Write-Info "  ARN: $($service.ServiceArn)"
        }
    } catch {
        Write-Error-Custom "Failed to get deployment status: $_"
    }
}

# Show usage/help
function Show-Help {
    Write-Section "IT Ops Dashboard - AWS Deployment Script"
    
    Write-Host @"
Usage: .\deploy.ps1 -Action <action> -Environment <environment> -AWSRegion <region>

Actions:
  test-local          Test Docker image locally
  build               Build Docker image
  setup-ecr           Setup AWS ECR repository
  deploy-apprunner    Deploy to AWS App Runner (RECOMMENDED)
  deploy-ecs          Deploy to AWS ECS (Manual)
  status              Check deployment status
  help                Show this help message

Parameters:
  -Action             Action to perform (default: help)
  -Environment        Environment name: dev, staging, prod (default: dev)
  -AWSRegion          AWS Region (default: us-east-1)
  -DockerImage        Docker image name (default: it-ops-dashboard)

Examples:
  # Test locally
  .\deploy.ps1 -Action test-local

  # Deploy to App Runner
  .\deploy.ps1 -Action deploy-apprunner -Environment prod -AWSRegion us-east-1

  # Check status
  .\deploy.ps1 -Action status

Full Deployment Workflow:
  1. .\deploy.ps1 -Action build
  2. .\deploy.ps1 -Action test-local
  3. .\deploy.ps1 -Action setup-ecr
  4. .\deploy.ps1 -Action deploy-apprunner -Environment prod

"@
}

# Main execution
function Main {
    switch ($Action) {
        "test-local" {
            Test-Prerequisites
            Build-Docker
            Test-Docker
            Write-Success "Local testing completed successfully!"
        }
        
        "build" {
            Test-Prerequisites
            Build-Docker
            Write-Success "Build completed successfully!"
        }
        
        "setup-ecr" {
            Test-Prerequisites
            $ecr = Setup-ECR
            Write-Success "ECR setup completed!"
            Write-Info "Repository: $($ecr.Repository)"
        }
        
        "deploy-apprunner" {
            Test-Prerequisites
            Build-Docker
            Test-Docker
            $ecr = Setup-ECR
            $repository = Push-To-ECR -Repository $ecr.Repository
            $url = Deploy-To-AppRunner -ImageRepository $repository
            Write-Success "Deployment completed successfully!"
            Write-Info "Your service is available at: $url"
        }
        
        "deploy-ecs" {
            Test-Prerequisites
            Build-Docker
            Test-Docker
            $ecr = Setup-ECR
            $repository = Push-To-ECR -Repository $ecr.Repository
            Deploy-To-ECS -ImageUri "$repository`:latest"
        }
        
        "status" {
            Get-DeploymentStatus
        }
        
        default {
            Show-Help
        }
    }
}

# Run main function
Main
