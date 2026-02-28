"""
DocuSign e-signature integration utilities
"""
from config.settings import DOCUSIGN_ENABLED, DOCUSIGN_CLIENT_ID, DOCUSIGN_CLIENT_SECRET, DOCUSIGN_BASE_URL
import requests
from datetime import datetime
from typing import Dict, List


class DocuSignIntegration:
    """Handle DocuSign API integration"""
    
    def __init__(self):
        self.client_id = DOCUSIGN_CLIENT_ID
        self.client_secret = DOCUSIGN_CLIENT_SECRET
        self.base_url = DOCUSIGN_BASE_URL
        self.access_token = None
    
    def authenticate(self, username: str, password: str) -> bool:
        """Authenticate with DocuSign"""
        if not DOCUSIGN_ENABLED:
            print("DocuSign integration is not enabled")
            return False
        
        try:
            auth_url = f"{self.base_url}/oauth/token"
            
            response = requests.post(
                auth_url,
                data={
                    "grant_type": "password",
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "username": username,
                    "password": password,
                    "scope": "signature impersonation"
                },
                timeout=10
            )
            
            if response.status_code == 200:
                self.access_token = response.json()["access_token"]
                return True
            else:
                print(f"Authentication failed: {response.text}")
                return False
        
        except Exception as e:
            print(f"DocuSign authentication error: {e}")
            return False
    
    def send_for_signature(
        self,
        document_path: str,
        recipient_email: str,
        recipient_name: str,
        subject: str = "Please Sign This Document",
        message: str = "Please review and sign this document."
    ) -> Dict:
        """
        Send document for e-signature
        
        Returns:
            {
                "status": "sent|error",
                "envelope_id": "...",
                "error": "..."
            }
        """
        if not self.access_token:
            return {"status": "error", "error": "Not authenticated with DocuSign"}
        
        try:
            # Read document
            with open(document_path, "rb") as f:
                document_data = f.read()
            
            # Prepare envelope
            envelope_definition = {
                "emailSubject": subject,
                "emailBlurb": message,
                "documents": [
                    {
                        "documentBase64": document_data.hex(),
                        "name": f.name,
                        "documentId": "1"
                    }
                ],
                "recipients": {
                    "signers": [
                        {
                            "email": recipient_email,
                            "name": recipient_name,
                            "recipientId": "1",
                            "routingOrder": "1",
                            "signHereTabs": [
                                {
                                    "documentId": "1",
                                    "pageNumber": "1",
                                    "xPosition": "100",
                                    "yPosition": "100"
                                }
                            ]
                        }
                    ]
                },
                "status": "sent"
            }
            
            # Send to DocuSign
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                f"{self.base_url}/v2.1/accounts/{{accountId}}/envelopes",
                json=envelope_definition,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 201:
                envelope_id = response.json()["envelopeId"]
                return {
                    "status": "sent",
                    "envelope_id": envelope_id
                }
            else:
                return {
                    "status": "error",
                    "error": response.text
                }
        
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def get_envelope_status(self, envelope_id: str) -> Dict:
        """Get status of a DocuSign envelope"""
        if not self.access_token:
            return {"status": "error", "error": "Not authenticated"}
        
        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }
            
            response = requests.get(
                f"{self.base_url}/v2.1/accounts/{{accountId}}/envelopes/{envelope_id}",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "status": "success",
                    "envelope_status": data.get("status"),
                    "recipients": data.get("recipients", {})
                }
            else:
                return {
                    "status": "error",
                    "error": response.text
                }
        
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }


def is_docusign_enabled() -> bool:
    """Check if DocuSign is enabled"""
    return DOCUSIGN_ENABLED and bool(DOCUSIGN_CLIENT_ID) and bool(DOCUSIGN_CLIENT_SECRET)