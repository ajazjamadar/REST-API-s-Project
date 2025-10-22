from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity, get_jwt, get_current_user
from passlib.hash import pbkdf2_sha256
from datetime import datetime
import os
import sys
from pathlib import Path

# Add parent directory to path to import email_service
sys.path.insert(0, str(Path(__file__).parent.parent))
from email_service import email_service

from db import db
from models import UserModel
from schemas import UserSchema, UserRegisterSchema, UserLoginSchema, UserUpdateSchema, UserPublicSchema
from auth_decorators import admin_required, is_current_user_admin
from blocklist import add_token_to_blocklist, get_blocklist_size, clear_blocklist

blp = Blueprint("auth", __name__, description="Authentication and user operations")


@blp.route("/register")
class UserRegister(MethodView):
    @blp.arguments(UserRegisterSchema)
    @blp.response(201, UserSchema)
    def post(self, user_data):
        """Register a new user"""
        # Sanitize username (convert to lowercase, strip whitespace)
        username = user_data["username"].strip().lower()
        
        # Check if username already exists (case-insensitive)
        if UserModel.query.filter(db.func.lower(UserModel.username) == username).first():
            abort(409, message="A user with that username already exists")
        
        # Email is now required - sanitize and check uniqueness
        email = user_data["email"].strip().lower()
        if UserModel.query.filter(db.func.lower(UserModel.email) == email).first():
            abort(409, message="A user with that email already exists")
        
        # Validate password strength (additional check beyond schema)
        password = user_data["password"]
        if len(password) < 6:
            abort(400, message="Password must be at least 6 characters long")
        
        # Create user with hashed password
        user = UserModel(
            username=username,
            email=email,
            password=pbkdf2_sha256.hash(password),
            first_name=user_data.get("first_name"),
            last_name=user_data.get("last_name"),
            is_active=True,
            is_admin=False
        )
        
        try:
            db.session.add(user)
            db.session.commit()
            
            # Send HTML welcome email using email service
            email_service.send_welcome_email(
                user_email=email,
                user_name=user.first_name or username,
                username=username
            )
        except Exception as e:
            db.session.rollback()
            abort(500, message=f"An error occurred while creating the user: {str(e)}")
        
        return user


@blp.route("/login")
class UserLogin(MethodView):
    @blp.arguments(UserLoginSchema)
    def post(self, user_data):
        """Login and get access and refresh tokens"""
        # Case-insensitive username lookup
        username = user_data["username"].strip().lower()
        user = UserModel.query.filter(db.func.lower(UserModel.username) == username).first()
        
        # Verify user exists and is active
        if not user:
            abort(401, message="Invalid username or password")
        
        if not user.is_active:
            abort(403, message="Account is disabled")
        
        # Verify password
        if not pbkdf2_sha256.verify(user_data["password"], user.password):
            abort(401, message="Invalid username or password")
        
        # Update last login time
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Create tokens
        access_token = create_access_token(identity=user.id, fresh=True)
        refresh_token = create_refresh_token(identity=user.id)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "is_admin": user.is_admin
            }
        }, 200


@blp.route("/refresh")
class TokenRefresh(MethodView):
    @jwt_required(refresh=True)
    def post(self):
        """
        Get a new access token using refresh token.
        
        Security features:
        - Validates user is still active
        - Access token is marked as non-fresh (fresh=False)
        - Optionally rotates refresh token for enhanced security
        
        For sensitive operations (password change, etc.), user must login again
        to get a fresh token.
        """
        current_user_id = get_jwt_identity()
        
        # Verify user still exists and is active
        user = UserModel.query.get(current_user_id)
        if not user:
            abort(401, message="User not found")
        
        if not user.is_active:
            abort(403, message="Account is disabled. Cannot refresh token.")
        
        # Create new access token (non-fresh)
        new_access_token = create_access_token(identity=current_user_id, fresh=False)
        
        # Optional: Token rotation for enhanced security
        # Uncomment to issue a new refresh token and revoke the old one
        # refresh_jti = get_jwt()["jti"]
        # add_token_to_blocklist(refresh_jti)  # Revoke old refresh token
        # new_refresh_token = create_refresh_token(identity=current_user_id)
        # return {
        #     "access_token": new_access_token,
        #     "refresh_token": new_refresh_token
        # }, 200
        
        return {
            "access_token": new_access_token
        }, 200


@blp.route("/logout")
class UserLogout(MethodView):
    @jwt_required()
    def post(self):
        """
        Logout user by revoking the access token.
        Both access and refresh tokens should be revoked for complete logout.
        """
        jti = get_jwt()["jti"]  # Get JWT ID from current token
        add_token_to_blocklist(jti)
        
        return {
            "message": "Successfully logged out",
            "hint": "Your access token has been revoked. If you have a refresh token, logout again with it to revoke both tokens."
        }, 200


@blp.route("/logout/refresh")
class UserLogoutRefresh(MethodView):
    @jwt_required(refresh=True)
    def post(self):
        """
        Logout by revoking the refresh token.
        Use this endpoint with your refresh token to complete logout.
        """
        jti = get_jwt()["jti"]  # Get JWT ID from refresh token
        add_token_to_blocklist(jti)
        
        return {
            "message": "Refresh token revoked successfully",
            "hint": "Both tokens are now revoked. Please login again to access the API."
        }, 200


@blp.route("/user")
class UserInfo(MethodView):
    @jwt_required()
    @blp.response(200, UserSchema)
    def get(self):
        """Get current user information (requires authentication)"""
        current_user_id = get_jwt_identity()
        user = UserModel.query.get_or_404(current_user_id)
        return user
    
    @jwt_required()
    @blp.arguments(UserUpdateSchema)
    @blp.response(200, UserSchema)
    def put(self, user_data):
        """Update current user information (requires authentication, password change requires fresh token)"""
        current_user_id = get_jwt_identity()
        user = UserModel.query.get_or_404(current_user_id)
        
        # If changing password or email, require fresh token
        if "password" in user_data or ("email" in user_data and user_data["email"] != user.email):
            from flask_jwt_extended import verify_jwt_in_request
            verify_jwt_in_request(fresh=True)
        
        # Check if email is being changed and already exists
        if "email" in user_data and user_data["email"] != user.email:
            existing_user = UserModel.query.filter_by(email=user_data["email"]).first()
            if existing_user:
                abort(409, message="A user with that email already exists")
        
        # Update user fields
        if "email" in user_data:
            user.email = user_data["email"]
        if "first_name" in user_data:
            user.first_name = user_data["first_name"]
        if "last_name" in user_data:
            user.last_name = user_data["last_name"]
        if "password" in user_data:
            user.password = pbkdf2_sha256.hash(user_data["password"])
        
        user.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            abort(500, message="An error occurred while updating the user")
        
        return user
    
    @jwt_required()
    @blp.response(204)
    def delete(self):
        """Delete current user account (requires authentication)"""
        current_user_id = get_jwt_identity()
        user = UserModel.query.get_or_404(current_user_id)
        
        try:
            db.session.delete(user)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            abort(500, message="An error occurred while deleting the user")
        
        return {"message": "User account deleted"}


@blp.route("/users")
class UserList(MethodView):
    @jwt_required()
    @blp.response(200, UserPublicSchema(many=True))
    def get(self):
        """Get all users (public information only, requires authentication)"""
        users = UserModel.query.filter_by(is_active=True).all()
        return users


@blp.route("/user/<int:user_id>")
class UserById(MethodView):
    @jwt_required()
    @blp.response(200, UserPublicSchema)
    def get(self, user_id):
        """Get public user information by ID (requires authentication)"""
        user = UserModel.query.get_or_404(user_id)
        return user
    
    @jwt_required()
    @admin_required()
    @blp.response(204)
    def delete(self, user_id):
        """Delete any user account (admin only)"""
        user = UserModel.query.get_or_404(user_id)
        
        # Prevent admin from deleting themselves
        current_user_id = get_jwt_identity()
        if user.id == current_user_id:
            abort(400, message="You cannot delete your own admin account")
        
        try:
            db.session.delete(user)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            abort(500, message="An error occurred while deleting the user")
        
        return {"message": f"User {user.username} deleted successfully"}


@blp.route("/admin/users")
class AdminUserList(MethodView):
    @jwt_required()
    @admin_required()
    @blp.response(200, UserSchema(many=True))
    def get(self):
        """Get all users with full details (admin only)"""
        users = UserModel.query.all()
        return users


@blp.route("/admin/user/<int:user_id>/toggle-admin")
class ToggleAdminStatus(MethodView):
    @jwt_required()
    @admin_required()
    @blp.response(200, UserSchema)
    def post(self, user_id):
        """Toggle admin status for a user (admin only)"""
        user = UserModel.query.get_or_404(user_id)
        
        # Prevent removing your own admin status
        current_user_id = get_jwt_identity()
        if user.id == current_user_id:
            abort(400, message="You cannot modify your own admin status")
        
        user.is_admin = not user.is_admin
        user.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            abort(500, message="An error occurred while updating admin status")
        
        return user


@blp.route("/admin/user/<int:user_id>/toggle-active")
class ToggleActiveStatus(MethodView):
    @jwt_required()
    @admin_required()
    @blp.response(200, UserSchema)
    def post(self, user_id):
        """Toggle active status for a user (admin only)"""
        user = UserModel.query.get_or_404(user_id)
        
        # Prevent deactivating your own account
        current_user_id = get_jwt_identity()
        if user.id == current_user_id:
            abort(400, message="You cannot deactivate your own account")
        
        user.is_active = not user.is_active
        user.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            abort(500, message="An error occurred while updating active status")
        
        status = "activated" if user.is_active else "deactivated"
        return user


@blp.route("/me/claims")
class MyClaims(MethodView):
    @jwt_required()
    def get(self):
        """Get current user's JWT claims"""
        claims = get_jwt()
        identity = get_jwt_identity()
        
        return {
            "user_id": identity,
            "claims": claims
        }


@blp.route("/admin/blocklist")
class AdminBlocklist(MethodView):
    @admin_required()
    def get(self):
        """Get blocklist statistics (Admin only)"""
        return {
            "blocklist_size": get_blocklist_size(),
            "message": "Number of revoked tokens currently in blocklist"
        }


@blp.route("/admin/blocklist/clear")
class AdminBlocklistClear(MethodView):
    @admin_required()
    def post(self):
        """Clear all tokens from blocklist (Admin only)"""
        previous_size = get_blocklist_size()
        clear_blocklist()
        
        return {
            "message": "Blocklist cleared successfully",
            "tokens_removed": previous_size
        }, 200
