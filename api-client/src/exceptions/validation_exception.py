class ValidationException(Exception):
    def __init__(self, message: str = "Validation failed"):
        super().__init__(message)
