class MFAException(Exception):
    def __init__(self, message: str = "MFA verification failed"):
        super().__init__(message)
