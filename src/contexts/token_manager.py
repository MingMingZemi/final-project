from datetime import datetime

import jwt


class TokenManager:
    """
    Manages JWT tokens for user authentication and session management.
    Handles token generation and validation.
    """

    def __init__(self, email=None):
        """
        Initialize the TokenManager with an email.
        Generates a token and extracts its expiry timestamp.
        """
        self.email = email
        token = self.generate_token()
        # Decode the JWT token without verifying the signature to get payload
        payload = jwt.decode(token, options={"verify_signature": False})
        expiry = payload.get("exp")

        self.token = token
        # Store expiry as ISO formatted string for easy comparison
        self.expiry = datetime.fromtimestamp(expiry).isoformat()

    def is_token_valid(self):
        """Check if the current token is valid (not expired)."""
        if not self.token or not self.expiry:
            return False
        return datetime.now() < datetime.fromisoformat(self.expiry)

    def get_token(self):
        """Return the current token if valid, otherwise re-initialise."""
        if not self.is_token_valid():
            self.init(self.email)
        return self.token

    def get_email(self):
        """Return the email associated with this token manager."""
        if not self.email:
            return None
        return self.email

    def generate_token(self):
        """Generate a new JWT token using the jobgen_generate_token function."""
        from contexts.jobgen_service import jobgen_generate_token

        return jobgen_generate_token(self.email)
