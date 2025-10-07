# 🚀 Deployment Guide

**Options for deploying your Market Intelligence automation system**

## 🎯 Deployment Options Overview

| Option | Complexity | Cost | Reliability | Best For |
|--------|------------|------|-------------|----------|
| **Local Machine** | ⭐ | Free | ⭐⭐ | Testing, personal use |
| **VPS/Cloud Server** | ⭐⭐ | $5-20/month | ⭐⭐⭐⭐ | Production use |
| **Docker Container** | ⭐⭐⭐ | $10-50/month | ⭐⭐⭐⭐⭐ | Scalable production |
| **Serverless (AWS Lambda)** | ⭐⭐⭐⭐ | $1-10/month | ⭐⭐⭐⭐⭐ | Cost-effective at scale |

## 💻 Option 1: Local Machine (Easiest)

**Best for**: Testing, personal use, small teams

### Pros
- ✅ Free
- ✅ Easy setup
- ✅ Full control
- ✅ No additional infrastructure

### Cons
- ❌ Requires computer to stay on
- ❌ Not reliable for production
- ❌ Manual maintenance

### Setup

```bash
# Already done if you followed setup guide!
python main.py schedule
```

**Keep Running**:
- Leave terminal open
- Computer must stay on
- Use `screen` or `tmux` for persistence:

```bash
# Install screen
sudo apt install screen  # Linux
brew install screen      # macOS

# Start persistent session
screen -S market-intel
python main.py schedule

# Detach: Ctrl+A, then D
# Reattach: screen -r market-intel
```

## ☁️ Option 2: VPS/Cloud Server (Recommended)

**Best for**: Production use, reliability, small to medium scale

### Choose a Provider

| Provider | Starting Price | Recommendation |
|----------|---------------|----------------|
| **DigitalOcean** | $6/month | ⭐⭐⭐⭐⭐ Great for beginners |
| **Linode** | $5/month | ⭐⭐⭐⭐ Good performance |
| **AWS EC2** | $5-10/month | ⭐⭐⭐ More complex setup |
| **Google Cloud** | $5-10/month | ⭐⭐⭐ Good integration options |
| **Vultr** | $6/month | ⭐⭐⭐⭐ Good value |

### DigitalOcean Setup (Recommended)

#### 1. Create Droplet

1. Sign up at https://digitalocean.com
2. Create new Droplet:
   - **Image**: Ubuntu 22.04 LTS
   - **Size**: Basic plan, $6/month (1GB RAM, 1 vCPU)
   - **Authentication**: SSH key (recommended) or password
   - **Hostname**: market-intel

#### 2. Connect and Setup

```bash
# Connect to your server
ssh root@your-server-ip

# Update system
apt update && apt upgrade -y

# Install Python and Git
apt install python3 python3-pip git -y

# Clone your project
git clone <your-repo-url> /opt/market-intel
cd /opt/market-intel

# Install dependencies
pip3 install -r requirements.txt

# Copy your configuration
# Upload your .env and config.yaml files via scp or edit directly
nano .env
nano config.yaml
```

#### 3. Setup as System Service

```bash
# Create service file
sudo nano /etc/systemd/system/market-intel.service
```

Add this content:

```ini
[Unit]
Description=Market Intelligence Automation
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/market-intel
ExecStart=/usr/bin/python3 main.py schedule
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
# Enable service
sudo systemctl enable market-intel

# Start service
sudo systemctl start market-intel

# Check status
sudo systemctl status market-intel

# View logs
sudo journalctl -u market-intel -f
```

### Maintenance

```bash
# Check if running
sudo systemctl status market-intel

# Restart service
sudo systemctl restart market-intel

# Update code
cd /opt/market-intel
git pull
sudo systemctl restart market-intel

# View logs
sudo journalctl -u market-intel --since "1 hour ago"
```

## 🐳 Option 3: Docker Container

**Best for**: Consistent environments, easy scaling, DevOps workflows

### Create Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories
RUN mkdir -p data logs

# Run the application
CMD ["python", "main.py", "schedule"]
```

### Docker Compose Setup

```yaml
# docker-compose.yml
version: '3.8'

services:
  market-intel:
    build: .
    container_name: market-intel
    restart: unless-stopped
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./.env:/app/.env
      - ./config.yaml:/app/config.yaml
    environment:
      - TZ=America/New_York
```

### Deploy with Docker

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f market-intel

# Update
docker-compose pull
docker-compose up -d

# Stop
docker-compose down
```

### Deploy to Cloud with Docker

**Digital Ocean App Platform**:
```bash
# Push to GitHub, then connect to DO App Platform
# Automatic deployments from git pushes
```

**AWS ECS**:
```bash
# Push image to ECR
aws ecr create-repository --repository-name market-intel
docker build -t market-intel .
docker tag market-intel:latest aws-account.dkr.ecr.region.amazonaws.com/market-intel:latest
docker push aws-account.dkr.ecr.region.amazonaws.com/market-intel:latest
```

## ⚡ Option 4: Serverless (AWS Lambda)

**Best for**: Cost-effective at scale, no server management

### Pros
- ✅ No server maintenance
- ✅ Automatic scaling
- ✅ Pay only when running
- ✅ High reliability

### Cons
- ❌ Complex setup
- ❌ Cold start delays
- ❌ 15-minute execution limit
- ❌ Requires code modifications

### Serverless Setup

#### 1. Install Serverless Framework

```bash
npm install -g serverless
```

#### 2. Create serverless.yml

```yaml
service: market-intel

provider:
  name: aws
  runtime: python3.9
  region: us-east-1
  environment:
    OPENAI_API_KEY: ${env:OPENAI_API_KEY}
    NOTION_TOKEN: ${env:NOTION_TOKEN}
    NOTION_DATABASE_ID: ${env:NOTION_DATABASE_ID}

functions:
  marketIntel:
    handler: lambda_handler.handler
    timeout: 900  # 15 minutes max
    events:
      - schedule: cron(0 9 1 * ? *)  # 1st day of month at 9 AM

plugins:
  - serverless-python-requirements
```

#### 3. Create Lambda Handler

```python
# lambda_handler.py
import json
from src.market_intel import run_market_intelligence

def handler(event, context):
    try:
        results = run_market_intelligence()

        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Market intelligence analysis completed',
                'results': results
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e)
            })
        }
```

#### 4. Deploy

```bash
# Deploy to AWS
serverless deploy

# Test function
serverless invoke -f marketIntel

# View logs
serverless logs -f marketIntel
```

## 📊 Monitoring and Maintenance

### Health Checks

Create a simple health check script:

```python
# health_check.py
import os
import sys
from datetime import datetime, timedelta
from src.database import SnapshotDatabase

def check_system_health():
    issues = []

    # Check database
    try:
        db = SnapshotDatabase("data/snapshots.db")
        stats = db.get_database_stats()

        if stats['total_snapshots'] == 0:
            issues.append("No snapshots in database")

    except Exception as e:
        issues.append(f"Database error: {e}")

    # Check recent logs
    log_file = f"logs/market_intel_{datetime.now().strftime('%Y%m%d')}.log"
    if not os.path.exists(log_file):
        issues.append("No log file for today")

    # Check environment
    required_env = ['OPENAI_API_KEY', 'NOTION_TOKEN', 'NOTION_DATABASE_ID']
    for env_var in required_env:
        if not os.getenv(env_var):
            issues.append(f"Missing environment variable: {env_var}")

    if issues:
        print("❌ Health check failed:")
        for issue in issues:
            print(f"  - {issue}")
        sys.exit(1)
    else:
        print("✅ System healthy")
        sys.exit(0)

if __name__ == "__main__":
    check_system_health()
```

### Monitoring Setup

**Basic Monitoring** (cron job):
```bash
# Add to crontab (crontab -e)
0 10 * * * cd /opt/market-intel && python3 health_check.py || echo "Market Intel health check failed" | mail -s "Alert" your@email.com
```

**Advanced Monitoring** (using external services):
- **UptimeRobot**: Monitor HTTP endpoint
- **Pingdom**: Website monitoring
- **DataDog**: Application performance monitoring
- **New Relic**: Infrastructure monitoring

### Backup Strategy

```bash
# Backup script
#!/bin/bash
DATE=$(date +%Y%m%d)
BACKUP_DIR="/opt/backups/market-intel"

mkdir -p $BACKUP_DIR

# Backup database
cp /opt/market-intel/data/snapshots.db $BACKUP_DIR/snapshots_$DATE.db

# Backup configuration
cp /opt/market-intel/config.yaml $BACKUP_DIR/config_$DATE.yaml

# Backup logs (last 7 days)
find /opt/market-intel/logs -name "*.log" -mtime -7 -exec cp {} $BACKUP_DIR/ \;

# Upload to cloud storage (optional)
# aws s3 sync $BACKUP_DIR s3://your-backup-bucket/market-intel/

echo "Backup completed: $BACKUP_DIR"
```

### Update Strategy

```bash
# update.sh
#!/bin/bash
cd /opt/market-intel

# Backup current version
cp -r . /opt/backups/market-intel-$(date +%Y%m%d)

# Pull updates
git pull

# Update dependencies
pip3 install -r requirements.txt --upgrade

# Restart service
sudo systemctl restart market-intel

# Check status
sleep 5
sudo systemctl status market-intel

echo "Update completed"
```

## 🔐 Security Considerations

### Server Security

```bash
# Update system regularly
apt update && apt upgrade -y

# Configure firewall
ufw enable
ufw allow ssh
ufw allow 80   # If running web interface
ufw allow 443  # If running HTTPS

# Disable root login (after setting up user account)
sed -i 's/PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config
systemctl reload sshd
```

### Application Security

- ✅ **Environment variables**: Never commit API keys
- ✅ **File permissions**: Restrict access to config files
- ✅ **Network access**: Limit outbound connections if possible
- ✅ **Logging**: Don't log sensitive information
- ✅ **Updates**: Keep dependencies updated

```bash
# Secure file permissions
chmod 600 .env
chmod 644 config.yaml
chmod 755 main.py
```

## 📈 Cost Optimization

### Monthly Cost Estimates

| Deployment Option | Compute | Storage | Network | Total |
|-------------------|---------|---------|---------|-------|
| **Local Machine** | $0 | $0 | $0 | **$0** |
| **VPS (DigitalOcean)** | $6 | $0 | $0 | **$6** |
| **Docker + VPS** | $6 | $1 | $0 | **$7** |
| **AWS Lambda** | $1 | $1 | $0 | **$2** |

**Plus API costs**:
- OpenAI: ~$0.05-0.10 per competitor per month
- Notion: Free

### Optimization Tips

1. **Right-size your server**: Start small, scale up if needed
2. **Use spot instances**: Save 50-70% on AWS/GCP
3. **Optimize API calls**: Batch requests, cache results
4. **Monitor usage**: Set up billing alerts
5. **Clean up regularly**: Remove old logs and data

## 🎉 Recommendation

**For most users**, we recommend **Option 2: VPS/Cloud Server** because it offers:

- ✅ Simple setup and maintenance
- ✅ Reliable 24/7 operation
- ✅ Good performance
- ✅ Reasonable cost ($6/month)
- ✅ Easy to debug and update

**Next Steps**:
1. Choose your deployment option
2. Follow the specific setup guide
3. Test thoroughly
4. Set up monitoring
5. Create backup strategy

Your market intelligence system will now run automatically and reliably! 🚀