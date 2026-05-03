# Deployment Guide

Complete instructions for deploying the Payment Reconciliation application to production.

---

## Table of Contents

1. [Render.com](#rendercom) ⭐ Recommended
2. [Railway.app](#railwayapp)
3. [Heroku](#heroku)
4. [Docker](#docker)
5. [AWS](#aws)
6. [Production Checklist](#production-checklist)

---

## Render.com

### ⭐ Recommended for This Project

Render is free, easy, and perfect for Django apps.

### Step-by-Step

#### 1. Create Render Account

1. Go to [render.com](https://render.com)
2. Sign up with GitHub/Google
3. Verify email

#### 2. Push Code to GitHub

```bash
# Initialize git (if not already)
git init
git add .
git commit -m "Initial commit: Payment Reconciliation App"

# Create repo on GitHub and push
git remote add origin https://github.com/YOUR_USERNAME/payment-reconciliation.git
git branch -M main
git push -u origin main
```

#### 3. Create Web Service on Render

1. **Dashboard** → **Create** → **Web Service**
2. **Connect Repository:**
   - Select your GitHub repo
   - Allow Render to connect GitHub

3. **Configure:**
   - **Name:** `payment-reconciliation`
   - **Environment:** `Python 3`
   - **Region:** Select closest to you
   - **Branch:** `main`

4. **Build Command:**
   ```
   pip install -r requirements.txt
   ```

5. **Start Command:**
   ```
   gunicorn paymentreconciliation.wsgi:application
   ```

6. **Environment Variables:**
   ```
   DEBUG=False
   SECRET_KEY=your-very-secret-random-key-here
   ALLOWED_HOSTS=payment-reconciliation.onrender.com
   CORS_ALLOWED_ORIGINS=https://payment-reconciliation.onrender.com
   ```

7. **Deploy:** Click **Deploy Service**

#### 4. Verify Deployment

```bash
# Wait 2-3 minutes for build
# Check logs in Render dashboard
# Visit: https://payment-reconciliation.onrender.com
```

**Your app is now live! 🎉**

---

## Railway.app

### Alternative Option

Railway is also beginner-friendly.

### Step-by-Step

#### 1. Create Railway Account

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Authorize GitHub access

#### 2. Create New Project

1. **Dashboard** → **New Project**
2. **Deploy from GitHub repo**
3. Select your repository

#### 3. Configure

1. **Environment:**
   - Railway auto-detects Django
   - Adds `PORT` variable automatically

2. **Add Environment Variables:**
   ```
   DEBUG=False
   SECRET_KEY=your-very-secret-random-key-here
   ALLOWED_HOSTS=your-railway-url.railway.app
   ```

3. **Add Postgres Database (Optional):**
   - **Add Service** → **PostgreSQL**
   - Automatically sets `DATABASE_URL`

#### 4. Deploy

```bash
# Push to GitHub to trigger deploy
git push origin main

# Monitor in Railway dashboard
```

---

## Heroku

### Legacy Platform (Free tier removed)

If you have Heroku credits:

### Step-by-Step

#### 1. Install Heroku CLI

```bash
brew install heroku
heroku login
```

#### 2. Create Procfile and runtime.txt

Already created in project! ✅

#### 3. Deploy

```bash
# Create Heroku app
heroku create payment-reconciliation

# Set environment variables
heroku config:set DEBUG=False
heroku config:set SECRET_KEY=your-secret-key

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

---

## Docker

### Self-Hosted or Cloud Deployment

#### 1. Build Docker Image

```bash
# Build
docker build -t payment-reconciliation .

# Test locally
docker run -p 8000:8000 -e DEBUG=True payment-reconciliation

# Visit http://localhost:8000
```

#### 2. Push to Docker Hub

```bash
# Tag image
docker tag payment-reconciliation YOUR_DOCKERHUB_USERNAME/payment-reconciliation:latest

# Login
docker login

# Push
docker push YOUR_DOCKERHUB_USERNAME/payment-reconciliation:latest
```

#### 3. Deploy to Cloud

**Docker Compose (Recommended for local):**

```bash
docker-compose up
```

**Cloud Platforms:**
- **AWS ECS:** Push image to ECR, create task definition
- **Google Cloud Run:** Deploy containerized service
- **DigitalOcean App Platform:** Connect Docker repo
- **Render:** Use Docker deployment option

---

## AWS

### Enterprise Deployment

#### Option 1: Elastic Beanstalk (Easiest)

```bash
# Install AWS CLI
pip install awsebcli

# Initialize
eb init -p "Python 3.11" payment-reconciliation

# Create environment
eb create prod

# Deploy
eb deploy

# Open
eb open
```

#### Option 2: EC2 + RDS

1. **Launch EC2 Instance:**
   - Ubuntu 22.04
   - t3.small or larger
   - Security group: Allow 80, 443, 22

2. **Connect and Setup:**
   ```bash
   ssh -i key.pem ubuntu@your-instance-ip
   
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python and dependencies
   sudo apt install python3-pip python3-venv nginx -y
   
   # Clone repo
   git clone your-repo.git
   cd payment-reconciliation
   
   # Create virtual env
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Create .env
   cp .env.example .env
   # Edit .env with production values
   ```

3. **Setup Gunicorn:**
   ```bash
   pip install gunicorn
   gunicorn paymentreconciliation.wsgi:application --bind 0.0.0.0:8000
   ```

4. **Setup Nginx Reverse Proxy:**
   ```bash
   sudo nano /etc/nginx/sites-available/default
   ```
   
   Add:
   ```nginx
   upstream django_app {
       server 127.0.0.1:8000;
   }
   
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://django_app;
       }
   }
   ```
   
   ```bash
   sudo systemctl restart nginx
   ```

5. **Setup SSL (Let's Encrypt):**
   ```bash
   sudo apt install certbot python3-certbot-nginx -y
   sudo certbot --nginx -d your-domain.com
   ```

6. **Setup Systemd Service:**
   ```bash
   sudo nano /etc/systemd/system/django.service
   ```
   
   Add:
   ```ini
   [Unit]
   Description=Django Payment Reconciliation
   After=network.target
   
   [Service]
   Type=notify
   User=ubuntu
   WorkingDirectory=/home/ubuntu/payment-reconciliation
   ExecStart=/home/ubuntu/payment-reconciliation/venv/bin/gunicorn paymentreconciliation.wsgi
   Restart=always
   
   [Install]
   WantedBy=multi-user.target
   ```
   
   ```bash
   sudo systemctl enable django
   sudo systemctl start django
   ```

---

## Production Checklist

### Security

- [ ] `DEBUG=False`
- [ ] `SECRET_KEY` is strong and random
- [ ] `ALLOWED_HOSTS` is set correctly
- [ ] HTTPS enabled (SSL/TLS)
- [ ] CORS origins restricted
- [ ] Database password is strong
- [ ] API keys are secure
- [ ] No sensitive data in git history

### Performance

- [ ] Database indexed properly
- [ ] Static files minified
- [ ] Gzip compression enabled
- [ ] Caching implemented
- [ ] CDN for static files
- [ ] Database connection pooling
- [ ] Load balancer configured

### Monitoring

- [ ] Error tracking (Sentry)
- [ ] Performance monitoring (New Relic)
- [ ] Uptime monitoring
- [ ] Log aggregation
- [ ] Alert system
- [ ] Backup automated

### Infrastructure

- [ ] Automatic backups enabled
- [ ] Database replicated
- [ ] Load balanced
- [ ] Auto-scaling configured
- [ ] Disaster recovery plan
- [ ] DDoS protection
- [ ] WAF rules configured

### Code Quality

- [ ] Code reviewed
- [ ] Tests passing (90%+ coverage)
- [ ] No hardcoded credentials
- [ ] Dependencies up-to-date
- [ ] Documentation complete
- [ ] Performance optimized

### Deployment

- [ ] Staging environment tested
- [ ] Deployment procedure documented
- [ ] Rollback procedure ready
- [ ] Monitoring dashboards set up
- [ ] Team trained on deployment
- [ ] Incident response plan

---

## Production Settings Template

Create `production_settings.py`:

```python
from .settings import *

# Security
DEBUG = False
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_SECURITY_POLICY = {
    "default-src": ("'self'",),
}

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/var/log/django/error.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
        },
    },
}

# Caching
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': os.environ.get('REDIS_URL'),
    }
}
```

---

## Environment Variables Checklist

Production `.env`:

```
# Django
DEBUG=False
SECRET_KEY=<long-random-string>
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Security
SECURE_SSL_REDIRECT=True
CSRF_COOKIE_SECURE=True
SESSION_COOKIE_SECURE=True

# API
CORS_ALLOWED_ORIGINS=https://yourdomain.com

# Bolna Integration
BOLNA_API_KEY=<your-api-key>
BOLNA_AGENT_ID=<agent-id>

# Monitoring
SENTRY_DSN=<sentry-dsn>

# Email (optional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=<email>
EMAIL_HOST_PASSWORD=<password>
```

---

## Monitoring Tools

### Recommended Stack

1. **Error Tracking:** Sentry
2. **Performance:** New Relic or DataDog
3. **Uptime:** Pingdom or UptimeRobot
4. **Logs:** ELK Stack or LogRocket
5. **Analytics:** Mixpanel or Amplitude

### Sentry Setup

```python
import sentry_sdk

sentry_sdk.init(
    dsn=os.environ.get("SENTRY_DSN"),
    traces_sample_rate=1.0,
    environment="production"
)
```

---

## Rollback Procedure

```bash
# If new deployment causes issues:

# Option 1: Render
# Dashboard → Previous Deployments → Redeploy

# Option 2: Git
git revert HEAD
git push origin main

# Option 3: Database
# If migrations failed:
python manage.py migrate old_migration_name
```

---

## Cost Optimization

| Platform | Free Tier | Cost Notes |
|----------|-----------|-----------|
| Render | 750 hrs/month | 🟢 Good for small apps |
| Railway | $5 credit/month | 🟢 Pay-as-you-go, very cheap |
| Heroku | Removed ❌ | $7+/month now |
| AWS | Eligible for free tier | Complex pricing |
| DigitalOcean | Droplet: $6/month | 💰 Cheapest for dedicated |

**Recommendation:** Start with Render (free + easy), migrate to Railway or DigitalOcean as you scale.

---

## Domain Setup

### Connect Custom Domain

1. **Get Domain:**
   - GoDaddy, Namecheap, Route53

2. **Configure DNS:**
   - Add CNAME to platform (Render/Railway docs)
   - Or use A record with IP

3. **Enable SSL:**
   - Auto via Let's Encrypt (most platforms)
   - Or manual certificate

4. **Test:**
   ```bash
   curl https://yourdomain.com/check-invoice/?id=INV-101
   ```

---

## Backup Strategy

### Automated Backups

```python
# In management command (run daily via cron)
from django.core.management.base import BaseCommand
from django.db import connection
import boto3

class Command(BaseCommand):
    def handle(self, *args, **options):
        # Dump database
        os.system('pg_dump $DATABASE_URL > backup.sql')
        
        # Upload to S3
        s3 = boto3.client('s3')
        s3.upload_file('backup.sql', 'backups', 'backup.sql')
        
        self.stdout.write("Backup completed")
```

---

## Scaling

### Horizontal Scaling

1. **Database:**
   - PostgreSQL with read replicas
   - Redis cache layer

2. **Application:**
   - Multiple Gunicorn workers
   - Load balancer (Nginx)
   - Auto-scaling group

3. **Static Files:**
   - S3 + CloudFront CDN

### Vertical Scaling

- Increase instance size
- More memory/CPU
- Better database hardware

---

## Support

For deployment issues:
1. Check platform-specific documentation
2. Review logs in platform dashboard
3. Test locally with production settings
4. Contact platform support

---

**Deploy with confidence! 🚀**
