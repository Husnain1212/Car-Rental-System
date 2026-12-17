import hashlib
import hmac
import os

ROLE_ADMIN = "admin"
ROLE_CUSTOMER = "customer"
MIN_PASSWORD = 6


class User:
    """A login account: admin or customer."""

    def __init__(self, username, full_name, role, salt, password_hash):
        """Create an account and check the username, name and role."""
        username = username.strip().lower()
        if not (3 <= len(username) <= 20
                and username.replace("_", "").isalnum()):
            raise ValueError(
                "Username must be 3-20 letters, digits or underscores.")
        if not full_name.strip():
            raise ValueError("Full name is required.")
        if role not in (ROLE_ADMIN, ROLE_CUSTOMER):
            raise ValueError(f"Unknown role: {role}")
        self.username = username
        self.full_name = full_name.strip()
        self.role = role
        self.salt = salt
        self.password_hash = password_hash

    def __str__(self):
        """Return a short description of the account."""
        return f"{self.full_name} ({self.username}, {self.role})"

    @staticmethod
    def hash_password(password, salt):
        """Return the salted PBKDF2 hash of a password as hex text."""
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt),
            100_000)
        return digest.hex()

    @classmethod
    def create(cls, username, full_name, role, password):
        """Create a new account from a plain-text password."""
        if len(password) < MIN_PASSWORD:
            raise ValueError(
                f"Password must have at least {MIN_PASSWORD} characters.")
        salt = os.urandom(16).hex()
        return cls(username, full_name, role, salt,
                   cls.hash_password(password, salt))

    def is_admin(self):
        """Return True if this account is an administrator."""
        return self.role == ROLE_ADMIN

    def verify_password(self, password):
        """Return True if the typed password is correct."""
        typed = self.hash_password(password, self.salt)
        return hmac.compare_digest(typed, self.password_hash)

    def to_row(self):
        """Convert the account to a list for the CSV file."""
        return [self.username, self.full_name, self.role, self.salt,
                self.password_hash]

    @classmethod
    def from_row(cls, row):
        """Create a User from a CSV row."""
        return cls(row[0], row[1], row[2], row[3], row[4])
