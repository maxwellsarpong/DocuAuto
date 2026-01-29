# DocuAuto - Legal Document Automation

A secure document-automation web app for law firms that generates client-ready legal documents from structured intake data.

## Features

### ✅ Core Features
- **Template Library**: Upload and manage DOCX templates with merge fields
- **Dynamic Intake Forms**: Map forms to templates with conditional logic and validations
- **One-Click Generation**: Instantly produce correctly formatted DOCX/PDF documents
- **Client/Matter Database**: Store inputs and reuse data across documents
- **Document Management**: Track versions and access generated documents
- **Audit Logging**: Complete activity tracking (who, what, when)

### 🔐 Security
- Role-based access control (Admin, Attorney, Paralegal, Staff)
- Data encryption for client information
- Secure authentication with password hashing
- Comprehensive audit logs
- IP address tracking

### 🎨 Branding
- Customizable letterhead and signatures
- Firm information in all documents
- Footer text and formatting
- Custom color schemes

### 📧 Integrations
- Email delivery (SMTP, SendGrid, AWS SES)
- E-signature hooks (DocuSign ready)
- Document versioning
- Secure storage

## Project Structure

```
DocuAuto/
├── app/
│   └── dashboard.py              # Main Streamlit app
├── config/
│   └── settings.py               # Configuration settings
├── database/
│   ├── models.py                 # SQLAlchemy models
│   └── session.py                # Database session management
├── modules/
│   ├── templates.py              # Template management
│   ├── document_generation.py    # Document generation
│   ├── client_matter.py          # Client/matter management
│   └── admin.py                  # Admin functions
├── utils/
│   ├── auth.py                   # Authentication/authorization
│   ├── security.py               # Encryption & hashing
│   ├── document_generator.py     # Document utilities
│   └── audit.py                  # Audit logging
├── documents/
│   ├── templates/                # Template files
│   ├── generated/                # Generated documents
│   └── uploads/                  # Uploaded files
├── requirements.txt              # Python dependencies
├── setup.py                      # Database initialization
└── run.sh                         # Startup script
```

## Installation

### Prerequisites
- Python 3.8+
- pip
- Virtual environment (recommended)

### Setup

1. **Clone and navigate to the project:**
```bash
cd /Users/maxwellsarpong/Desktop/DocuAuto
```

2. **Create and activate virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Initialize database:**
```bash
python setup.py
```

5. **Run the application:**
```bash
streamlit run app/dashboard.py
```

The app will open at `http://localhost:8501`

## Demo Credentials

```
Admin:    username: admin       | password: admin
Attorney: username: attorney    | password: demo123
Paralegal: username: paralegal  | password: demo123
Staff:    username: staff       | password: demo123
```

⚠️ **IMPORTANT**: Change all default passwords in production!

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Database
DATABASE_URL=sqlite:///docuauto.db
ENCRYPTION_KEY=your-encryption-key-here

# Email
EMAIL_PROVIDER=smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=noreply@lawfirm.com

# DocuSign (optional)
DOCUSIGN_ENABLED=False
DOCUSIGN_CLIENT_ID=your-client-id
DOCUSIGN_CLIENT_SECRET=your-secret

# Firm Information
FIRM_NAME=Your Law Firm, LLC
FIRM_ADDRESS=123 Main Street, New York, NY 10001
FIRM_PHONE=(555) 123-4567
FIRM_EMAIL=info@lawfirm.com
FIRM_WEBSITE=www.lawfirm.com
```

## Usage Guide

### 1. Upload Templates
- Navigate to **Templates** → **Upload Template**
- Select a DOCX file with merge fields (format: «FieldName»)
- System automatically extracts merge fields

### 2. Configure Intake Forms
- Go to **Templates** → **Configure Forms**
- Map merge fields to form inputs
- Add conditional logic and validations
- Set required fields

### 3. Manage Clients & Matters
- **Clients**: Add client information
- **Matters**: Create case/project records linked to clients
- Store reusable data

### 4. Generate Documents
- **Generate Document** workflow:
  1. Select template
  2. Choose client and matter
  3. Complete intake form
  4. Select output format (DOCX/PDF)
  5. Add signature blocks
  6. Click generate and download

### 5. Admin Functions
- **Users**: Create and manage user accounts
- **Audit Log**: Review all activities
- **Settings**: Customize branding and firm info

## Database Models

### User
- Credentials and role-based permissions
- Activity tracking

### Client
- Client information and contact details
- Encrypted sensitive data

### Matter
- Case/project information
- Linked to clients
- Stores intake data

### Template
- DOCX/PDF template files
- Merge field definitions
- Intake form configuration

### GeneratedDocument
- Records of generated documents
- Version tracking
- E-signature status

### AuditLog
- Complete activity history
- User actions and changes
- IP address logging

## Security Considerations

### Production Deployment
1. Change all default passwords
2. Use strong `ENCRYPTION_KEY`
3. Set up HTTPS/SSL certificate
4. Use PostgreSQL instead of SQLite
5. Enable user authentication provider (OAuth, SAML)
6. Implement rate limiting
7. Regular security audits
8. Enable backups

### Data Protection
- All client data is encrypted at rest
- Passwords hashed with bcrypt
- Audit trail for compliance
- GDPR-compliant data handling

## Feature Roadmap

### Phase 2
- [ ] DocuSign integration for e-signatures
- [ ] Batch document generation
- [ ] Advanced reporting and analytics
- [ ] Client portal for document access
- [ ] Integration with practice management software

### Phase 3
- [ ] Multi-tenant support
- [ ] OCR for template analysis
- [ ] AI-assisted field mapping
- [ ] Mobile app

## Troubleshooting

### Database Errors
```bash
# Reset database (development only)
rm docuauto.db
python setup.py
```

### Port Already in Use
```bash
# Run on different port
streamlit run app/dashboard.py --server.port 8502
```

### Import Errors
```bash
# Ensure project root is in Python path
python -c "import sys; sys.path.insert(0, '.'); from database import models"
```

## API Reference

### Document Generation
```python
from utils.document_generator import generate_document_from_template

success = generate_document_from_template(
    template_path="documents/templates/agreement.docx",
    merge_data={"client_name": "John Doe", "date": "2024-01-22"},
    output_path="documents/generated/agreement_final.docx",
    firm_info={...}
)
```

### Audit Logging
```python
from utils.audit import log_action

log_action(
    db=db,
    user_id=1,
    action="generate_document",
    entity_type="GeneratedDocument",
    entity_id=123,
    description="Generated contract for client",
    changes={"template_id": 1}
)
```

## Support & Contribution

For issues, questions, or contributions, please contact the development team.

## License

Proprietary - All Rights Reserved

## Version History

- **v1.0.0** (2024-01-22) - Initial release
  - Template management
  - Intake forms
  - Document generation
  - Client/matter database
  - Audit logging
  - Role-based access control
