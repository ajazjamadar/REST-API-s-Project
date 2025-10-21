# JWT Claims and Authorization Guide

## 🔐 JWT Claims System

### Custom Claims Added to Tokens

When a user logs in, the JWT token includes these custom claims:

```json
{
  "sub": 1,                          // User ID (standard claim)
  "is_admin": false,                  // Admin role flag
  "username": "john_doe",             // Username
  "email": "john@example.com",        // User email
  "is_active": true,                  // Account active status
  "full_name": "John Doe"            // Full name
}
```

### JWT Callbacks in `app.py`

#### 1. `@jwt.additional_claims_loader`
Adds custom claims to the JWT token when created.

```python
@jwt.additional_claims_loader
def add_claims_to_jwt(identity):
    user = UserModel.query.get(identity)
    if user:
        return {
            "is_admin": user.is_admin,
            "username": user.username,
            "email": user.email,
            "is_active": user.is_active,
            "full_name": user.full_name
        }
    return {...}  # Default values if user not found
```

#### 2. `@jwt.user_identity_loader`
Defines what gets stored as the token identity (user ID).

```python
@jwt.user_identity_loader
def user_identity_lookup(user):
    return user.id if hasattr(user, 'id') else user
```

#### 3. `@jwt.user_lookup_loader`
Loads the full user object from the token identity.

```python
@jwt.user_lookup_loader
def user_lookup_callback(_jwt_header, jwt_data):
    identity = jwt_data["sub"]
    return UserModel.query.filter_by(id=identity).one_or_none()
```

#### 4. `@jwt.token_verification_loader`
Additional verification - checks if user account is still active.

```python
@jwt.token_verification_loader
def verify_token_claims(jwt_header, jwt_data):
    user_id = jwt_data.get("sub")
    if user_id:
        user = UserModel.query.get(user_id)
        if user and not user.is_active:
            return False  # Token invalid if user deactivated
    return True
```

---

## 🛡️ Authorization Decorators

### Available Decorators (in `auth_decorators.py`)

#### 1. `@admin_required()`
Requires the user to be an admin.

**Usage:**
```python
@jwt_required()
@admin_required()
def admin_only_endpoint():
    # Only admins can access this
    pass
```

**Error Response (403):**
```json
{
  "message": "Admin access required"
}
```

#### 2. Fresh Token Verification
For sensitive operations (password change, email change).

**Usage:**
```python
@jwt_required()
def update_user():
    # Check if changing password/email
    if changing_password_or_email:
        verify_jwt_in_request(fresh=True)
    # Proceed with update
```

**Error Response (401):**
```json
{
  "message": "The token is not fresh",
  "error": "fresh_token_required"
}
```

---

## 🎯 Helper Functions

### 1. `get_current_user_id()`
Get the current authenticated user's ID.

```python
from auth_decorators import get_current_user_id

@jwt_required()
def my_endpoint():
    user_id = get_current_user_id()
    # Use user_id
```

### 2. `get_current_user_claims()`
Get all custom claims from the token.

```python
from auth_decorators import get_current_user_claims

@jwt_required()
def my_endpoint():
    claims = get_current_user_claims()
    username = claims.get("username")
    is_admin = claims.get("is_admin")
```

### 3. `is_current_user_admin()`
Check if current user is admin.

```python
from auth_decorators import is_current_user_admin

@jwt_required()
def my_endpoint():
    if is_current_user_admin():
        # Admin-specific logic
        pass
```

### 4. `get_current_user()` (from Flask-JWT-Extended)
Get the full User object.

```python
from flask_jwt_extended import get_current_user

@jwt_required()
def my_endpoint():
    user = get_current_user()
    # user is a UserModel instance
```

---

## 📋 New Admin Endpoints

### 1. View JWT Claims
```http
GET /me/claims
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "user_id": 1,
  "claims": {
    "is_admin": false,
    "username": "john_doe",
    "email": "john@example.com",
    "is_active": true,
    "full_name": "John Doe"
  }
}
```

### 2. Get All Users (Admin Only)
```http
GET /admin/users
Authorization: Bearer <admin_access_token>
```

**Response:** Full user details including passwords (hashed)

### 3. Delete Any User (Admin Only)
```http
DELETE /user/<user_id>
Authorization: Bearer <admin_access_token>
```

**Protections:**
- Admin cannot delete their own account
- Returns 403 if not admin

### 4. Toggle Admin Status (Admin Only)
```http
POST /admin/user/<user_id>/toggle-admin
Authorization: Bearer <admin_access_token>
```

**Response:**
```json
{
  "id": 2,
  "username": "jane_doe",
  "is_admin": true,
  "updated_at": "2025-10-21T12:00:00"
}
```

**Protections:**
- Admin cannot modify their own admin status

### 5. Toggle Active Status (Admin Only)
```http
POST /admin/user/<user_id>/toggle-active
Authorization: Bearer <admin_access_token>
```

**Protections:**
- Admin cannot deactivate their own account
- Deactivated users' tokens become invalid

---

## 🔄 Token Freshness

### What is a Fresh Token?

- **Fresh Token:** Obtained directly from login (POST /login)
- **Non-Fresh Token:** Obtained from refresh (POST /refresh)

### When Fresh Tokens Are Required

1. **Changing Password**
   ```http
   PUT /user
   Authorization: Bearer <fresh_access_token>
   {
     "password": "NewPassword123"
   }
   ```

2. **Changing Email**
   ```http
   PUT /user
   Authorization: Bearer <fresh_access_token>
   {
     "email": "newemail@example.com"
   }
   ```

### How to Get a Fresh Token

**Option 1:** Login again
```http
POST /login
{
  "username": "john_doe",
  "password": "password123"
}
```
Returns fresh `access_token`

**Option 2:** Not available via refresh (by design for security)

---

## 🔒 Security Features

### 1. Active User Check
Tokens are automatically invalidated if user account is deactivated.

```python
@jwt.token_verification_loader
def verify_token_claims(jwt_header, jwt_data):
    user_id = jwt_data.get("sub")
    if user_id:
        user = UserModel.query.get(user_id)
        if user and not user.is_active:
            return False  # Token becomes invalid
    return True
```

### 2. Admin Protection
Admin endpoints reject non-admin users:

```python
@admin_required()
def admin_endpoint():
    # Only executed if is_admin = True in claims
```

### 3. Fresh Token Protection
Sensitive operations require fresh login:

```python
verify_jwt_in_request(fresh=True)
```

---

## 📊 Complete Endpoint Protection Matrix

| Endpoint | Protection | Fresh Required | Admin Required |
|----------|------------|----------------|----------------|
| POST /register | None | No | No |
| POST /login | None | No | No |
| POST /refresh | JWT (refresh) | No | No |
| POST /logout | JWT | No | No |
| GET /user | JWT | No | No |
| PUT /user | JWT | Yes (password/email) | No |
| DELETE /user | JWT | No | No |
| GET /users | JWT | No | No |
| GET /user/<id> | JWT | No | No |
| DELETE /user/<id> | JWT + Admin | No | Yes |
| GET /admin/users | JWT + Admin | No | Yes |
| POST /admin/user/<id>/toggle-admin | JWT + Admin | No | Yes |
| POST /admin/user/<id>/toggle-active | JWT + Admin | No | Yes |
| GET /me/claims | JWT | No | No |

---

## 💻 Usage Examples

### Example 1: Check User Claims
```python
from flask_jwt_extended import jwt_required, get_jwt

@blp.route("/my-endpoint")
class MyEndpoint(MethodView):
    @jwt_required()
    def get(self):
        claims = get_jwt()
        
        if claims.get("is_admin"):
            # Admin-specific response
            return {"data": "admin_data"}
        else:
            # Regular user response
            return {"data": "user_data"}
```

### Example 2: Create Admin-Only Endpoint
```python
from flask_jwt_extended import jwt_required
from auth_decorators import admin_required

@blp.route("/admin/dashboard")
class AdminDashboard(MethodView):
    @jwt_required()
    @admin_required()
    def get(self):
        # Only admins reach here
        return {"message": "Welcome to admin dashboard"}
```

### Example 3: Require Fresh Token
```python
from flask_jwt_extended import jwt_required, verify_jwt_in_request

@blp.route("/sensitive-operation")
class SensitiveOp(MethodView):
    @jwt_required()
    def post(self, data):
        # Require fresh token for this operation
        verify_jwt_in_request(fresh=True)
        
        # Proceed with sensitive operation
        return {"message": "Sensitive operation completed"}
```

### Example 4: Get Current User Object
```python
from flask_jwt_extended import jwt_required, get_current_user

@blp.route("/my-profile")
class MyProfile(MethodView):
    @jwt_required()
    def get(self):
        user = get_current_user()
        # user is a full UserModel instance
        return {
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name
        }
```

---

## 🧪 Testing Admin Features

### 1. Create Admin User Manually
```python
from app import create_app
from models import UserModel
from db import db
from passlib.hash import pbkdf2_sha256

app = create_app()
with app.app_context():
    admin = UserModel(
        username="admin",
        email="admin@example.com",
        password=pbkdf2_sha256.hash("AdminPass123"),
        is_admin=True,
        is_active=True
    )
    db.session.add(admin)
    db.session.commit()
    print(f"Admin user created: {admin.username}")
```

### 2. Test Admin Endpoints
```bash
# Login as admin
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"AdminPass123"}'

# Use admin token
curl -X GET http://127.0.0.1:5000/admin/users \
  -H "Authorization: Bearer <admin_access_token>"
```

---

## ⚡ Quick Reference

### Get User ID
```python
from flask_jwt_extended import get_jwt_identity
user_id = get_jwt_identity()
```

### Get Claims
```python
from flask_jwt_extended import get_jwt
claims = get_jwt()
is_admin = claims.get("is_admin")
```

### Get User Object
```python
from flask_jwt_extended import get_current_user
user = get_current_user()
```

### Check if Admin
```python
from auth_decorators import is_current_user_admin
if is_current_user_admin():
    # Admin code
```

### Require Admin
```python
from auth_decorators import admin_required

@jwt_required()
@admin_required()
def endpoint():
    pass
```

### Require Fresh Token
```python
from flask_jwt_extended import verify_jwt_in_request
verify_jwt_in_request(fresh=True)
```

---

**Created:** October 21, 2025  
**Status:** Complete and Tested
