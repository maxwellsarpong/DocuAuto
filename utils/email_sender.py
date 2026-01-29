"""
Email delivery utilities
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from config.settings import (
    EMAIL_PROVIDER, SMTP_HOST, SMTP_PORT, SMTP_USERNAME, 
    SMTP_PASSWORD, FROM_EMAIL
)
from pathlib import Path


def send_email(to_email: str, subject: str, body: str, attachments: list = None) -> bool:
    """
    Send email with optional attachments
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Email body (HTML or plain text)
        attachments: List of file paths to attach
    """
    try:
        if EMAIL_PROVIDER == "smtp":
            return _send_smtp(to_email, subject, body, attachments)
        elif EMAIL_PROVIDER == "sendgrid":
            return _send_sendgrid(to_email, subject, body, attachments)
        else:
            return _send_smtp(to_email, subject, body, attachments)
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def _send_smtp(to_email: str, subject: str, body: str, attachments: list = None) -> bool:
    """Send email via SMTP"""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = FROM_EMAIL
        msg["To"] = to_email
        
        # Add body
        msg.attach(MIMEText(body, "html"))
        
        # Add attachments
        if attachments:
            for file_path in attachments:
                if Path(file_path).exists():
                    with open(file_path, "rb") as attachment:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(attachment.read())
                    
                    encoders.encode_base64(part)
                    part.add_header(
                        "Content-Disposition",
                        f"attachment; filename= {Path(file_path).name}",
                    )
                    msg.attach(part)
        
        # Send email
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.sendmail(FROM_EMAIL, to_email, msg.as_string())
        
        return True
    except Exception as e:
        print(f"SMTP error: {e}")
        return False


def _send_sendgrid(to_email: str, subject: str, body: str, attachments: list = None) -> bool:
    """Send email via SendGrid"""
    try:
        import os
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
        
        message = Mail(
            from_email=FROM_EMAIL,
            to_emails=to_email,
            subject=subject,
            html_content=body,
        )
        
        # Add attachments
        if attachments:
            for file_path in attachments:
                if Path(file_path).exists():
                    with open(file_path, "rb") as f:
                        file_content = f.read()
                    
                    attachment = Attachment(
                        FileContent(file_content.decode("base64")),
                        FileName(Path(file_path).name),
                        FileType("application/octet-stream"),
                        Disposition("attachment"),
                    )
                    message.attachment = attachment
        
        sg = SendGridAPIClient(os.environ.get("SENDGRID_API_KEY"))
        sg.send(message)
        return True
    except Exception as e:
        print(f"SendGrid error: {e}")
        return False


def create_document_delivery_email(
    recipient_name: str,
    document_name: str,
    firm_name: str,
    document_path: str = None
) -> str:
    """
    Create a professional email template for document delivery
    """
    html_body = f"""
    <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .header {{ background-color: #003366; color: white; padding: 20px; }}
                .content {{ padding: 20px; }}
                .footer {{ background-color: #f0f0f0; padding: 10px; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>{firm_name}</h2>
            </div>
            <div class="content">
                <p>Dear {recipient_name},</p>
                <p>Your requested document <strong>{document_name}</strong> is now ready.</p>
                <p>Please find the document attached to this email.</p>
                <p>If you have any questions or need modifications, please contact us.</p>
                <p>Best regards,<br>{firm_name}</p>
            </div>
            <div class="footer">
                <p>This is an automated message from {firm_name}. Please do not reply to this email.</p>
            </div>
        </body>
    </html>
    """
    return html_body
