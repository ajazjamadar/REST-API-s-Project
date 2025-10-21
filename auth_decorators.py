"""
JWT Authorization Decorators
Custom decorators for role-based access control
"""
from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt
from flask_smorest import abort


def admin_required():
    """
    Decorator to require admin role for endpoint access.
    Must be used after @jwt_required()
    
    Usage:
        @jwt_required()
        @admin_required()
        def admin_only_endpoint():
            ...
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if not claims.get("is_admin", False):
                abort(403, message="Admin access required")
            return fn(*args, **kwargs)
        return decorator
    return wrapper


def fresh_jwt_required():
    """
    Decorator to require a fresh JWT token.
    Fresh tokens are obtained directly from login, not from refresh.
    Use for sensitive operations like changing password or email.
    
    Usage:
        @fresh_jwt_required()
        def sensitive_endpoint():
            ...
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            from flask_jwt_extended import jwt_required
            # This will automatically check for fresh token
            return jwt_required(fresh=True)(fn)(*args, **kwargs)
        return decorator
    return wrapper


def get_current_user_id():
    """
    Get the current user ID from JWT token.
    Must be called within a JWT-protected route.
    
    Returns:
        int: User ID from token
    """
    from flask_jwt_extended import get_jwt_identity
    return get_jwt_identity()


def get_current_user_claims():
    """
    Get all custom claims from current JWT token.
    
    Returns:
        dict: Claims including is_admin, username, etc.
    """
    return get_jwt()


def is_current_user_admin():
    """
    Check if current user is an admin.
    Must be called within a JWT-protected route.
    
    Returns:
        bool: True if admin, False otherwise
    """
    claims = get_jwt()
    return claims.get("is_admin", False)
