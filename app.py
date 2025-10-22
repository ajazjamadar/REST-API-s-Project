import os
from flask import Flask, jsonify
from flask_smorest import Api
from flask_jwt_extended import JWTManager
from redis import Redis
from rq import Queue
from db import db
import models
from models import UserModel
from blocklist import is_token_revoked
from flask_migrate import Migrate

from resources.item import blp as ItemBlueprint
from resources.store import blp as StoreBlueprint
from settings import config
from resources.tag import blp as TagBlueprint
from resources.user import blp as UserBlueprint

def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")
    app.config.from_object(config[config_name])
    
    # Validate critical configuration
    if app.config["JWT_SECRET_KEY"] == "jwt-secret-key-change-in-production":
        if not app.config["DEBUG"]:
            raise ValueError("JWT_SECRET_KEY must be set in production! Run 'python generate_secret_key.py' to generate one.")
        else:
            app.logger.warning("⚠️  Using default JWT_SECRET_KEY! Run 'python generate_secret_key.py' to generate a secure key.")
    
    # SQLAlchemy configuration
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///data.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    
    # CORS configuration (optional - uncomment if needed)
    # from flask_cors import CORS
    # CORS(app, resources={r"/*": {"origins": os.getenv("CORS_ORIGINS", "*")}})
    
    # Initialize extensions
    db.init_app(app)

    # Migrate database changes
    migrate = Migrate(app, db)
    
    # Initialize Redis and RQ for background tasks
    try:
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        connection = Redis.from_url(redis_url)
        # Test connection
        connection.ping()
        app.queue = Queue("emails", connection=connection)
        app.logger.info(f"✅ Redis connected successfully at {redis_url}")
    except Exception as e:
        app.logger.warning(f"⚠️  Redis connection failed: {e}. Background tasks will run synchronously.")
        app.queue = None
    
    # Initialize Flask-Smorest API
    api = Api(app)
    
    # Initialize JWT Manager
    jwt = JWTManager(app)
    
    # JWT error handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "message": "The token has expired. Please refresh your token or login again.",
            "error": "token_expired",
            "hint": "Use POST /refresh with your refresh_token to get a new access_token"
        }), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            "message": "Invalid token. Signature verification failed.",
            "error": "invalid_token",
            "hint": "Please login again to get a valid token"
        }), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({
            "message": "Authentication required. Please login to get an access token.",
            "error": "authorization_required",
            "hint": "Use POST /login with your credentials to obtain a token"
        }), 401
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "message": "The token has been revoked. Please login again.",
            "error": "token_revoked",
            "hint": "This token was invalidated when you logged out"
        }), 401
    
    @jwt.token_verification_failed_loader
    def token_verification_failed_callback(jwt_header, jwt_payload):
        return jsonify({
            "message": "Token verification failed. User account may be disabled.",
            "error": "token_verification_failed",
            "hint": "Please contact administrator or login again"
        }), 401

    # Register blueprints
    api.register_blueprint(ItemBlueprint)
    api.register_blueprint(StoreBlueprint)
    api.register_blueprint(TagBlueprint)
    api.register_blueprint(UserBlueprint)
    
    # Additional JWT callbacks
    @jwt.needs_fresh_token_loader
    def token_not_fresh_callback(jwt_header, jwt_payload):
        return jsonify({
            "message": "The token is not fresh",
            "error": "fresh_token_required"
        }), 401
    
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        """
        Check if token has been revoked (blocklisted).
        Called automatically on every request with JWT.
        """
        jti = jwt_payload["jti"]  # JWT ID (unique identifier)
        return is_token_revoked(jti)
    
    @jwt.additional_claims_loader
    def add_claims_to_jwt(identity):
        """
        Add custom claims to JWT token.
        These claims are available via get_jwt() in protected routes.
        """
        user = UserModel.query.get(identity)
        if user:
            return {
                "is_admin": user.is_admin,
                "username": user.username,
                "email": user.email,
                "is_active": user.is_active,
                "full_name": user.full_name
            }
        return {
            "is_admin": False,
            "username": "unknown",
            "email": None,
            "is_active": False,
            "full_name": "Unknown User"
        }
    
    @jwt.user_identity_loader
    def user_identity_lookup(user):
        return user.id if hasattr(user, 'id') else user
    
    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        """
        Load user object from JWT token.
        Available via get_current_user() in protected routes.
        """
        identity = jwt_data["sub"]
        return UserModel.query.filter_by(id=identity).one_or_none()
    
    @jwt.token_verification_loader
    def verify_token_claims(jwt_header, jwt_data):
        """
        Additional token verification.
        Check if user is still active.
        """
        # Check if user account is still active
        user_id = jwt_data.get("sub")
        if user_id:
            user = UserModel.query.get(user_id)
            if user and not user.is_active:
                return False  # Token invalid if user is deactivated
        return True  # Token is valid
    
    # Global error handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "message": "Bad request",
            "error": str(error)
        }), 400
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "message": "Resource not found",
            "error": str(error)
        }), 404
    
    @app.errorhandler(409)
    def conflict(error):
        return jsonify({
            "message": "Conflict - Resource already exists",
            "error": str(error)
        }), 409
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            "message": "Internal server error",
            "error": str(error)
        }), 500
    
    # Health check endpoint
    @app.route("/health")
    def health_check():
        return jsonify({"status": "healthy", "version": app.config["API_VERSION"]}), 200
    
    # Create database tables before first request
    @app.before_request
    def create_tables():
        if not hasattr(app, '_tables_created'):
            db.create_all()
            app._tables_created = True
    
    return app


# Create app instance
app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
