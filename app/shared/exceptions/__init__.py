class TalkBotError(Exception):
    """Base exception for TalkBot application"""
    pass

class ValidationError(TalkBotError):
    """Raised when input validation fails"""
    pass

class NotFoundError(TalkBotError):
    """Base class for not found errors"""
    pass

class UserNotFoundError(NotFoundError):
    """Raised when user is not found"""
    pass

class CustomerNotFoundError(NotFoundError):
    """Raised when customer is not found"""
    pass

class CallScheduleNotFoundError(NotFoundError):
    """Raised when call schedule is not found"""
    pass

class DocumentNotFoundError(NotFoundError):
    """Raised when document is not found"""
    pass

class DictionaryNotFoundError(NotFoundError):
    """Raised when dictionary is not found"""
    pass

class AuthenticationError(TalkBotError):
    """Base class for authentication errors"""
    pass

class InvalidCredentialsError(AuthenticationError):
    """Raised when credentials are invalid"""
    pass

class TokenExpiredError(AuthenticationError):
    """Raised when JWT token is expired"""
    pass

class InsufficientPermissionsError(AuthenticationError):
    """Raised when user lacks required permissions"""
    pass

class DuplicateError(TalkBotError):
    """Base class for duplicate resource errors"""
    pass

class DuplicateUserError(DuplicateError):
    """Raised when trying to create duplicate user"""
    pass

class DuplicateCustomerError(DuplicateError):
    """Raised when trying to create duplicate customer"""
    pass

class ProcessingError(TalkBotError):
    """Base class for processing errors"""
    pass

class AudioProcessingError(ProcessingError):
    """Raised when audio processing fails"""
    pass

class GeminiServiceError(ProcessingError):
    """Raised when Gemini API fails"""
    pass

class VoiceCallError(ProcessingError):
    """Raised when voice call fails"""
    pass

class FileStorageError(TalkBotError):
    """Raised when file storage operations fail"""
    pass

class DatabaseError(TalkBotError):
    """Raised when database operations fail"""
    pass

class ConfigurationError(TalkBotError):
    """Raised when configuration is invalid"""
    pass
