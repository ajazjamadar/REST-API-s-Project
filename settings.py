"""
Application Settings and Configuration
Centralized configuration management for the Flask REST API
"""
import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class with common settings"""
    
    # Flask Core Settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # API Configuration
    API_TITLE = os.getenv('API_TITLE', 'Stores REST API')
    API_VERSION = os.getenv('API_VERSION', 'v1')
    API_URL = os.getenv('API_URL', 'http://localhost:5000')
    OPENAPI_VERSION = "3.0.3"
    OPENAPI_URL_PREFIX = "/"
    OPENAPI_SWAGGER_UI_PATH = "/swagger-ui"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    OPENAPI_REDOC_PATH = "/redoc"
    OPENAPI_REDOC_URL = "https://cdn.jsdelivr.net/npm/redoc@next/bundles/redoc.standalone.js"
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///data.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # Set to True to log SQL queries
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True,
        'max_overflow': 20
    }
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600)))  # 1 hour
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', 2592000)))  # 30 days
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'
    JWT_ERROR_MESSAGE_KEY = 'message'
    
    # Mailgun Email Configuration
    MAILGUN_API_KEY = os.getenv('MAILGUN_API_KEY')
    MAILGUN_DOMAIN = os.getenv('MAILGUN_DOMAIN')
    MAILGUN_FROM_EMAIL = f"{API_TITLE} <postmaster@{os.getenv('MAILGUN_DOMAIN', 'sandbox.mailgun.org')}>"
    EMAIL_TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), 'templates', 'emails')
    
    # Redis Configuration (for background tasks)
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
    RQ_REDIS_URL = REDIS_URL
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    CORS_ALLOW_HEADERS = ['Content-Type', 'Authorization']
    CORS_METHODS = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS']
    
    # Pagination Settings
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100
    
    # Rate Limiting (future implementation)
    RATELIMIT_ENABLED = os.getenv('RATELIMIT_ENABLED', 'False').lower() == 'true'
    RATELIMIT_DEFAULT = os.getenv('RATELIMIT_DEFAULT', '100/hour')
    RATELIMIT_STORAGE_URL = REDIS_URL
    
    # File Upload Settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max file size
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'txt', 'doc', 'docx'}
    
    # Security Settings
    SESSION_COOKIE_SECURE = True  # Only send cookies over HTTPS
    SESSION_COOKIE_HTTPONLY = True  # Prevent JavaScript access to session cookie
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOG_FILE = os.getenv('LOG_FILE', 'app.log')
    
    # Migration Configuration
    MIGRATION_DIR = os.path.join(os.path.dirname(__file__), 'migrations')
    
    # Admin User Configuration (for initial setup)
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD')  # Set in .env for security
    ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', 'admin@example.com')
    
    # Feature Flags
    ENABLE_EMAIL_NOTIFICATIONS = os.getenv('ENABLE_EMAIL_NOTIFICATIONS', 'True').lower() == 'true'
    ENABLE_BACKGROUND_TASKS = os.getenv('ENABLE_BACKGROUND_TASKS', 'True').lower() == 'true'
    ENABLE_METRICS = os.getenv('ENABLE_METRICS', 'False').lower() == 'true'
    
    # Application Metadata
    APP_NAME = API_TITLE
    APP_DESCRIPTION = "A production-ready REST API for managing stores, items, and inventory"
    APP_AUTHOR = "Your Name"
    APP_LICENSE = "MIT"
    APP_CONTACT = {
        "name": "API Support",
        "email": "support@example.com",
        "url": API_URL
    }
    
    @staticmethod
    def init_app(app):
        """Initialize application with this configuration"""
        # Create upload folder if it doesn't exist
        if not os.path.exists(Config.UPLOAD_FOLDER):
            os.makedirs(Config.UPLOAD_FOLDER)
        
        # Validate critical settings in production
        if not Config.DEBUG:
            if Config.SECRET_KEY == 'dev-secret-key-change-in-production':
                raise ValueError("SECRET_KEY must be set in production!")
            if Config.JWT_SECRET_KEY == 'jwt-secret-key-change-in-production':
                raise ValueError("JWT_SECRET_KEY must be set in production!")


class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    TESTING = False
    SQLALCHEMY_ECHO = True  # Log SQL queries in development
    SESSION_COOKIE_SECURE = False  # Allow HTTP in development
    
    # Override with local database for development
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://postgres:postgres@localhost:5432/stores_db'
    )
    
    # More verbose logging in development
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    TESTING = False
    SQLALCHEMY_ECHO = False
    
    # Strict security in production
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    
    # Production database (PostgreSQL recommended)
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    
    # Production logging
    LOG_LEVEL = 'WARNING'
    
    @staticmethod
    def init_app(app):
        """Production-specific initialization"""
        Config.init_app(app)
        
        # Send critical errors to admin via email (optional)
        import logging
        from logging.handlers import SMTPHandler
        
        if Config.MAILGUN_API_KEY and Config.ADMIN_EMAIL:
            mail_handler = SMTPHandler(
                mailhost='smtp.mailgun.org',
                fromaddr=Config.MAILGUN_FROM_EMAIL,
                toaddrs=[Config.ADMIN_EMAIL],
                subject='Application Error'
            )
            mail_handler.setLevel(logging.ERROR)
            app.logger.addHandler(mail_handler)


class TestingConfig(Config):
    """Testing environment configuration"""
    DEBUG = True
    TESTING = True
    
    # Use in-memory SQLite for tests
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_ECHO = False
    
    # Disable CSRF for testing
    WTF_CSRF_ENABLED = False
    
    # Shorter token expiration for tests
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=5)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(minutes=10)
    
    # Disable email sending in tests
    ENABLE_EMAIL_NOTIFICATIONS = False
    
    # Use fake Redis for testing
    REDIS_URL = 'redis://localhost:6379/1'  # Different DB for tests


class DockerConfig(Config):
    """Docker environment configuration"""
    DEBUG = os.getenv('FLASK_DEBUG', '0') == '1'
    
    # Docker-specific database connection
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://postgres:postgres@db:5432/stores_db'
    )
    
    # Docker-specific Redis connection
    REDIS_URL = os.getenv('REDIS_URL', 'redis://redis:6379')


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'docker': DockerConfig,
    'default': DevelopmentConfig
}


def get_config(config_name=None):
    """
    Get configuration class based on environment
    
    Args:
        config_name: Configuration name (development, production, testing, docker)
    
    Returns:
        Configuration class
    """
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    return config.get(config_name, DevelopmentConfig)


# Utility functions
def is_production():
    """Check if running in production environment"""
    return os.getenv('FLASK_ENV') == 'production'


def is_development():
    """Check if running in development environment"""
    return os.getenv('FLASK_ENV', 'development') == 'development'


def is_testing():
    """Check if running tests"""
    return os.getenv('FLASK_ENV') == 'testing'


def get_database_uri():
    """Get current database URI"""
    return Config.SQLALCHEMY_DATABASE_URI


def get_redis_uri():
    """Get current Redis URI"""
    return Config.REDIS_URL


# Export commonly used settings
__all__ = [
    'Config',
    'DevelopmentConfig',
    'ProductionConfig',
    'TestingConfig',
    'DockerConfig',
    'config',
    'get_config',
    'is_production',
    'is_development',
    'is_testing',
    'get_database_uri',
    'get_redis_uri'
]
