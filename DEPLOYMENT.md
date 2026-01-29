# DocuAuto Deployment Guide

## Development Quickstart

### Prerequisites
- Python 3.8+
- pip/conda
- macOS/Linux/Windows

### Local Setup (5 minutes)

```bash
# Navigate to project
cd /Users/maxwellsarpong/Desktop/DocuAuto

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database with demo data
python setup.py

# Run the application
streamlit run app/dashboard.py
```

App opens at: `http://localhost:8501`

Login: `admin` / `admin`

---

## Streamlit Configuration

Create `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#003366"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f0f0"
textColor = "#1f1f1f"
font = "sans serif"

[client]
showErrorDetails = false
maxUploadSize = 50

[server]
port = 8501
headless = true
runOnSave = true
```

---

## Environment Setup for Production

### 1. Create `.env` file

```bash
cp .env.example .env
# Edit .env with your values
```

### 2. Database Configuration

**For SQLite (Development):**
```env
DATABASE_URL=sqlite:///docuauto.db
```

**For PostgreSQL (Production):**
```bash
# Install PostgreSQL
# Create database
createdb docuauto

# Set connection string
DATABASE_URL=postgresql://username:password@localhost/docuauto
```

### 3. Security Configuration

```env
# Generate secure encryption key
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Set in .env
ENCRYPTION_KEY=your-generated-key-here

# Set other secrets
JWT_SECRET_KEY=your-random-secret-key
```

---

## Email Setup

### Gmail SMTP

```env
EMAIL_PROVIDER=smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-gmail@gmail.com
SMTP_PASSWORD=your-app-specific-password
FROM_EMAIL=noreply@lawfirm.com
```

**Steps:**
1. Enable 2FA in Google Account
2. Generate App Password
3. Use App Password as `SMTP_PASSWORD`

### SendGrid

```env
EMAIL_PROVIDER=sendgrid
SENDGRID_API_KEY=your-sendgrid-api-key
FROM_EMAIL=noreply@lawfirm.com
```

---

## DocuSign Integration

### Setup Steps

1. Create DocuSign account
2. Register application
3. Get Client ID and Secret
4. Set configuration:

```env
DOCUSIGN_ENABLED=True
DOCUSIGN_CLIENT_ID=your-client-id
DOCUSIGN_CLIENT_SECRET=your-client-secret
DOCUSIGN_BASE_URL=https://demo.docusign.net
```

For production, change BASE_URL to: `https://na3.docusign.net`

---

## Deployment Options

### Option 1: Heroku

```bash
# Install Heroku CLI
# Login
heroku login

# Create app
heroku create your-app-name

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Set environment variables
heroku config:set ENCRYPTION_KEY=your-key
heroku config:set FIRM_NAME="Your Firm Name"

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

### Option 2: AWS App Runner

```bash
# Create Dockerfile
# Push to ECR
# Deploy via App Runner console
```

### Option 3: Azure App Service

```bash
# Install Azure CLI
az login

# Create resource group
az group create --name DocuAuto --location eastus

# Create app service
az appservice plan create \
  --name DocuAutoPlan \
  --resource-group DocuAuto \
  --sku B1 --is-linux

# Deploy
az webapp up \
  --resource-group DocuAuto \
  --name docuauto-app \
  --runtime "PYTHON|3.9"
```

### Option 4: Docker

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app/dashboard.py", \
     "--server.port=8501", "--server.address=0.0.0.0"]
```

Build and run:

```bash
docker build -t docuauto .
docker run -p 8501:8501 docuauto
```

---

## Production Checklist

### Security
- [ ] Change all default passwords
- [ ] Generate strong ENCRYPTION_KEY
- [ ] Set DEBUG=False in config
- [ ] Enable HTTPS/SSL certificate
- [ ] Set up firewall rules
- [ ] Configure rate limiting
- [ ] Enable CORS restrictions
- [ ] Implement IP whitelisting

### Database
- [ ] Migrate to PostgreSQL
- [ ] Enable database encryption
- [ ] Set up automated backups
- [ ] Configure backup retention (30+ days)
- [ ] Test backup restoration
- [ ] Set up database monitoring
- [ ] Enable connection pooling

### Application
- [ ] Update dependencies to latest versions
- [ ] Run security audit: `pip-audit`
- [ ] Configure error tracking (Sentry)
- [ ] Set up application monitoring
- [ ] Configure logging aggregation
- [ ] Set up alerting rules
- [ ] Test load capacity

### User Management
- [ ] Create initial admin user (not "admin")
- [ ] Disable or remove demo accounts
- [ ] Implement strong password policy
- [ ] Set up 2FA (future enhancement)
- [ ] Configure OAuth provider (optional)
- [ ] Set session timeout

### Compliance
- [ ] Document data retention policy
- [ ] Set up audit log archival
- [ ] Implement GDPR compliance
- [ ] Configure data export capability
- [ ] Set up data deletion workflow
- [ ] Document access policies
- [ ] Regular security audits

### Operations
- [ ] Document deployment procedures
- [ ] Create runbooks for common issues
- [ ] Set up monitoring dashboards
- [ ] Configure auto-scaling (if cloud)
- [ ] Plan disaster recovery
- [ ] Document backup procedures
- [ ] Set up health checks

---

## Monitoring & Maintenance

### Key Metrics to Monitor

1. **Application Health**
   - Response time
   - Error rate
   - Active users
   - Database connections

2. **Database Health**
   - Query performance
   - Disk usage
   - Backup status
   - Connection pool usage

3. **Security**
   - Failed login attempts
   - Unusual audit activity
   - API rate limiting hits
   - Data access patterns

### Scheduled Maintenance

**Daily:**
- Review error logs
- Check disk space
- Monitor backup status

**Weekly:**
- Review audit logs
- Check user activity
- Update security patches

**Monthly:**
- Database optimization
- Performance tuning
- Security audit
- Backup restoration test

**Quarterly:**
- Security assessment
- Load testing
- Disaster recovery drill
- Update documentation

---

## Troubleshooting Deployment

### App Won't Start
```bash
# Check dependencies
pip install -r requirements.txt

# Check Python version
python --version  # Should be 3.8+

# Test imports
python -c "import streamlit; print(streamlit.__version__)"
```

### Database Connection Error
```bash
# Test connection
python -c "from database.session import SessionLocal; db = SessionLocal(); print('Connected')"

# Check DATABASE_URL in .env
cat .env | grep DATABASE_URL
```

### Port Already in Use
```bash
# Use different port
streamlit run app/dashboard.py --server.port 8502

# Or kill process on port 8501
lsof -i :8501
kill -9 <PID>
```

### Memory Issues
```bash
# Increase Python heap
export PYTHONUNBUFFERED=1

# Use production WSGI server
# Consider using gunicorn for production
```

---

## Performance Optimization

### Streamlit Caching
```python
@st.cache_data
def load_templates(db):
    return db.query(Template).all()
```

### Database Optimization
- Add indexes on frequently queried columns
- Use connection pooling (SQLAlchemy)
- Archive old generated documents
- Clean up old audit logs regularly

### Frontend Optimization
- Lazy load large lists
- Use pagination for document lists
- Compress images and PDFs
- Minimize API calls

---

## Backup & Recovery

### PostgreSQL Backup

```bash
# Create backup
pg_dump docuauto > backup.sql

# Restore backup
psql docuauto < backup.sql

# Automated daily backup
0 2 * * * pg_dump docuauto > /backups/docuauto_$(date +%Y%m%d).sql
```

### Documents Directory Backup

```bash
# Backup generated documents
tar -czf documents_backup.tar.gz documents/

# Sync to cloud storage
aws s3 sync documents/ s3://your-bucket/documents/
```

---

## Scaling for Multiple Users

### Phase 1: Single Server
- Current setup works for 10-50 users
- SQLite to PostgreSQL
- Add monitoring

### Phase 2: Load Balancing
- Multiple application instances
- Shared PostgreSQL database
- Redis for session management

### Phase 3: Microservices
- Separate document generation service
- Email service
- API service
- Worker services

---

## Version Control & CI/CD

### Git Setup
```bash
# Initialize repo
git init
git add .
git commit -m "Initial DocuAuto build"

# Create branches
git checkout -b develop
git checkout -b feature/new-feature
```

### GitHub Actions (CI/CD Example)
```yaml
name: Deploy to Heroku

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Heroku
        uses: akhileshns/heroku-deploy@v3.12.12
        with:
          heroku_api_key: ${{secrets.HEROKU_API_KEY}}
          heroku_app_name: "docuauto-app"
          heroku_email: ${{secrets.HEROKU_EMAIL}}
```

---

## Support & Resources

- **Streamlit Docs**: https://docs.streamlit.io
- **SQLAlchemy Docs**: https://docs.sqlalchemy.org
- **Python-DOCX**: https://python-docx.readthedocs.io
- **Cryptography**: https://cryptography.io

---

## Next Steps After Deployment

1. Set up monitoring and alerting
2. Configure automated backups
3. Plan scaling strategy
4. Document runbooks
5. Train team on deployment
6. Plan regular security audits
7. Schedule performance reviews
8. Plan for future enhancements

---

**Ready to deploy? Follow the checklist above and you'll have a production-ready legal document automation platform!**
