import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration"""
    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # Flask-Smorest
    PROPAGATE_EXCEPTIONS = True
    API_TITLE = os.getenv("API_TITLE", "Stores REST API")
    API_VERSION = os.getenv("API_VERSION", "v1")
    OPENAPI_VERSION = "3.0.3"
    OPENAPI_URL_PREFIX = "/"
    OPENAPI_SWAGGER_UI_PATH = "/swagger-ui"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    
    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///data.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-secret-key-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 3600))  # 1 hour default
    JWT_REFRESH_TOKEN_EXPIRES = int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", 2592000))  # 30 days default
    
    # JWT Advanced Configuration
    JWT_TOKEN_LOCATION = ["headers"]  # Where to look for JWT (headers, cookies, json, query_string)
    JWT_HEADER_NAME = "Authorization"  # Header name
    JWT_HEADER_TYPE = "Bearer"  # Token prefix
    
    # JWT Refresh Token Settings
    JWT_REFRESH_JSON_KEY = "refresh_token"  # Key name for refresh token in JSON
    JWT_ACCESS_JSON_KEY = "access_token"   # Key name for access token in JSON
    
    # JWT Error Messages
    JWT_ERROR_MESSAGE_KEY = "message"  # Key for error messages in responses
    
    # Optional: Enable CSRF protection for cookies (if using cookie-based JWTs)
    # JWT_COOKIE_CSRF_PROTECT = True
    # JWT_CSRF_IN_COOKIES = True
    
    # Optional: Token rotation (uncomment to enable automatic refresh token rotation)
    # JWT_REFRESH_TOKEN_ROTATION = True
    
    # Add CORS support if needed
    # CORS_HEADERS = "Content-Type"


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True


# Configuration dictionary
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig
}
