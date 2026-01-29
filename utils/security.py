"""
Security utilities: encryption, hashing, and authentication
"""
from cryptography.fernet import Fernet
from passlib.context import CryptContext
from config.settings import ENCRYPTION_KEY
import hashlib
import hmac
import base64

# Password hashing
# Use pbkdf2_sha256 for better compatibility with current environment (avoids bcrypt backend issues)
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Generate a proper Fernet key from the encryption key string
def get_fernet_key():
    """Generate a valid Fernet key from ENCRYPTION_KEY"""
    # Hash the key to get consistent 32 bytes, then base64 encode
    key_bytes = hashlib.sha256(ENCRYPTION_KEY.encode()).digest()
    return base64.urlsafe_b64encode(key_bytes)

cipher_suite = Fernet(get_fernet_key())


def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def encrypt_data(data: str) -> str:
    """Encrypt sensitive data"""
    try:
        f = Fernet(get_fernet_key())
        return f.encrypt(data.encode()).decode()
    except Exception as e:
        print(f"Encryption error: {e}")
        return data


def decrypt_data(encrypted_data: str) -> str:
    """Decrypt sensitive data"""
    try:
        f = Fernet(get_fernet_key())
        return f.decrypt(encrypted_data.encode()).decode()
    except Exception as e:
        print(f"Decryption error: {e}")
        return encrypted_data


def hash_file(file_path: str) -> str:
    """Generate SHA256 hash of a file for integrity verification"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def create_secure_token(data: str, secret: str = None) -> str:
    """Create HMAC token for secure operations"""
    if secret is None:
        secret = ENCRYPTION_KEY
    return hmac.new(
        secret.encode(),
        data.encode(),
        hashlib.sha256
    ).hexdigest()
