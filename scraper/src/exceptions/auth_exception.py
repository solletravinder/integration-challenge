class AuthException(Exception):
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message)
