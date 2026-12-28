
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError

# Create password hasher
password_hasher = PasswordHasher()


def hash_password(password):
    """Convert a password into a secure hash."""
    return password_hasher.hash(password)


def verify_password(password, password_hash):
    """Check whether the entered password is correct."""
    try:
        return password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError):
        return False
