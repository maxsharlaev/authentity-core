"""
Password service.
"""
import warnings
import sys
import io
from passlib.context import CryptContext

# Suppress bcrypt version warning from passlib
# This is a known issue: passlib tries to read bcrypt.__about__.__version__
# which doesn't exist in newer bcrypt versions, but functionality works fine
warnings.filterwarnings("ignore", category=UserWarning, module="passlib")

# Suppress stderr output during CryptContext initialization
# passlib prints "(trapped) error reading bcrypt version" to stderr
_original_stderr = sys.stderr
_suppressed_stderr = io.StringIO()

try:
    sys.stderr = _suppressed_stderr
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
finally:
    sys.stderr = _original_stderr
    # Clear the suppressed output
    _suppressed_stderr.close()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password against hash.

    Args:
        plain_password: Plain password
        hashed_password: Hashed password

    Returns:
        True if password is correct, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash password.

    Args:
        password: Plain password

    Returns:
        Hashed password
    """
    return pwd_context.hash(password)
