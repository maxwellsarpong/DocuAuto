# DocuAuto Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Initial Setup
```bash
cd /Users/maxwellsarpong/Desktop/DocuAuto

# Make run script executable
chmod +x run.sh

# Run setup
./run.sh
```

### Step 2: First Login
Open your browser to `http://localhost:8501`

**Default credentials:**
- Username: `admin`
- Password: `admin`

### Step 3: Upload Your First Template
1. Click **Templates** → **Upload Template**
2. Select a Word document (.docx) with merge fields
   - Format merge fields as: `«ClientName»`, `«Date»`, etc.
3. Fill in template details and upload
4. System automatically extracts merge fields

### Step 4: Configure Intake Form
1. Go to **Templates** → **Configure Forms**
2. Select your newly uploaded template
3. Map merge fields to form inputs:
   - Set field type (text, date, dropdown, etc.)
   - Mark required fields
   - Add validation rules
4. Save configuration

### Step 5: Create a Client & Matter
1. Click **Clients**
2. Add a new client with contact information
3. Click **Matters**
4. Create a matter linked to the client
5. Include case caption and county info

### Step 6: Generate Your First Document
1. Click **Generate Document**
2. Follow the workflow:
   - Select template
   - Choose client & matter
   - Complete intake form
   - Select output format (DOCX/PDF)
   - Click Generate
3. Download your document!

---

## 📚 Key Features Overview

### Templates
- Upload DOCX templates with merge fields
- Automatic field extraction
- Dynamic intake form mapping
- Multiple templates per category

### Document Generation
- One-click document creation
- Multiple format support (DOCX, PDF)
- Signature block automation
- Client data integration

### Client Management
- Store client information
- Link matters to clients
- Reuse data across documents
- Track engagement

### Matter Tracking
- Case/project management
- County and case caption tracking
- Matter status workflow
- Document history per matter

### Audit & Compliance
- Complete activity log
- User action tracking
- Document version history
- IP address logging

---

## 🔐 User Roles & Permissions

### Admin
- ✅ Manage all users
- ✅ View audit logs
- ✅ Configure system settings
- ✅ Create and manage templates
- ✅ Generate documents

### Attorney
- ✅ Create and manage templates
- ✅ Generate documents
- ✅ View audit logs
- ✅ Access all client/matter data

### Paralegal
- ✅ Manage templates
- ✅ Generate documents
- ✅ Create clients and matters
- ✅ View own activities

### Staff
- ✅ Generate documents
- ✅ View own activities
- ✅ Limited client/matter access

---

## 📋 Document Generation Workflow

```
Start
  ↓
Select Template
  ↓
Choose Client & Matter
  ↓
Complete Intake Form
  (Uses configured form fields)
  ↓
Configure Output
  (DOCX/PDF, signatures, etc.)
  ↓
Generate Document
  (Merge fields + data)
  ↓
Download/Send
  (Email, e-sign, archive)
  ↓
End
```

---

## 📁 Project Structure

```
DocuAuto/
├── app/dashboard.py              # Main app
├── config/settings.py            # Configuration
├── database/                     # Database layer
├── modules/                      # Feature modules
├── utils/                        # Utilities
├── documents/                    # Templates & generated files
├── requirements.txt              # Dependencies
└── setup.py                      # Database init
```

---

## 🔧 Configuration

### Basic Setup (.env)
```env
DATABASE_URL=sqlite:///docuauto.db
FIRM_NAME=Your Law Firm, LLC
FIRM_EMAIL=info@lawfirm.com
```

### Advanced Setup
- Email delivery (SMTP/SendGrid)
- DocuSign integration
- Custom branding
- See `.env.example` for full options

---

## 🐛 Troubleshooting

### Can't login?
- Ensure setup.py ran successfully
- Check database exists: `ls -la docuauto.db`
- Reset: `rm docuauto.db && python setup.py`

### Can't generate documents?
- Verify template is uploaded
- Check merge fields are properly formatted (`«FieldName»`)
- Ensure intake form is configured

### Port already in use?
```bash
streamlit run app/dashboard.py --server.port 8502
```

---

## 📧 Email Integration

To enable email delivery:

1. Set up SMTP in `.env`:
```env
EMAIL_PROVIDER=smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

2. Use in code:
```python
from utils.email_sender import send_email

send_email(
    to_email="client@example.com",
    subject="Your Document",
    body="<p>Your document is attached</p>",
    attachments=["documents/generated/contract.docx"]
)
```

---

## 📱 Mobile Access

DocuAuto is responsive and works on mobile devices:
- View documents on any device
- Fill intake forms on mobile
- Download generated documents

Access via: `http://your-server-ip:8501`

---

## 🔐 Security Checklist

Before production deployment:
- [ ] Change all default passwords
- [ ] Set strong `ENCRYPTION_KEY`
- [ ] Enable HTTPS/SSL
- [ ] Switch to PostgreSQL
- [ ] Set `DEBUG=False`
- [ ] Configure backups
- [ ] Review audit logs regularly
- [ ] Implement rate limiting

---

## 📞 Next Steps

1. **Customize branding**: Settings → Branding
2. **Add more templates**: Templates → Upload
3. **Invite team members**: Users → Add User
4. **Set up email**: Configure SMTP in .env
5. **Enable e-signatures**: Configure DocuSign

---

## 💡 Tips & Tricks

### Create a Template Library
- Organize by category (Contracts, Wills, etc.)
- Use consistent naming conventions
- Document merge field purposes

### Streamline Intake Forms
- Use conditional logic for optional fields
- Pre-fill common data from client record
- Add field validation rules

### Audit Trail
- Review logs regularly for compliance
- Export audit logs for legal holds
- Track template modifications

### Performance
- Archive old generated documents
- Clean up temporary uploads
- Use PostgreSQL for large databases

---

## 📖 Full Documentation

See `README.md` for:
- Complete API reference
- Advanced configuration
- Database schema
- Feature roadmap
- Contributing guidelines

---

**Questions?** Check the logs:
```bash
tail -f ~/.streamlit/logs/streamlit.log
```

Good luck with DocuAuto! 🎉
