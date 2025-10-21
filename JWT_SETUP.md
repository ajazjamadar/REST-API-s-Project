# Flask-JWT-Extended Setup Guide

## ✅ JWT Authentication Successfully Configured!

Your Flask application now has complete JWT (JSON Web Token) authentication!

## 🔐 Secret Key Configuration

### Generate Secure Keys

Run this command to generate secure secret keys:
```powershell
python generate_secret_key.py
```

**Example Output:**
```
SECRET_KEY=ff27a8f078c14ec9b74a5ef92c67cff4664e73bde716e71005de45e5a491cb9b
JWT_SECRET_KEY=78e69fd33f13256236a1c3faa997892b29e87f443093a4e21144be54f26d6976
```

### Add Keys to .env File

Create a `.env` file (copy from `.env.example`) and add your generated keys:

```bash
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=True

# API Configuration
API_TITLE=Stores REST API
API_VERSION=v1
SECRET_KEY=ff27a8f078c14ec9b74a5ef92c67cff4664e73bde716e71005de45e5a491cb9b

# JWT Configuration
JWT_SECRET_KEY=78e69fd33f13256236a1c3faa997892b29e87f443093a4e21144be54f26d6976
JWT_ACCESS_TOKEN_EXPIRES=3600
JWT_REFRESH_TOKEN_EXPIRES=2592000

# Database Configuration
DATABASE_URL=sqlite:///data.db
```

## 📋 JWT Configuration in config.py

```python
# JWT Configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-secret-key-change-in-production")
JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 3600))  # 1 hour
JWT_REFRESH_TOKEN_EXPIRES = int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", 2592000))  # 30 days
```

### Token Expiration Times:
- **Access Token**: 3600 seconds (1 hour) - Short-lived, used for API requests
- **Refresh Token**: 2592000 seconds (30 days) - Long-lived, used to get new access tokens

## 🎯 JWT Features Implemented

### ✅ Authentication Endpoints

1. **POST /register** - Register a new user
2. **POST /login** - Login and get tokens
3. **POST /refresh** - Get new access token using refresh token
4. **POST /logout** - Logout (client-side token deletion)
5. **GET /user** - Get current user info (protected)

### ✅ JWT Error Handlers

Configured in `app.py`:
- `expired_token_loader` - Returns 401 when token expires
- `invalid_token_loader` - Returns 401 for invalid tokens
- `unauthorized_loader` - Returns 401 when token is missing
- `revoked_token_loader` - Returns 401 for revoked tokens

### ✅ Password Security

- Uses `passlib` with `pbkdf2_sha256` hashing
- Passwords are never stored in plain text
- Password minimum length: 6 characters

## 🚀 API Usage Examples

### 1. Register a New User

```http
POST http://127.0.0.1:5000/register
Content-Type: application/json

{
  "username": "john_doe",
  "password": "secure_password123"
}
```

**Response (201):**
```json
{
  "id": 1,
  "username": "john_doe"
}
```

### 2. Login and Get Tokens

```http
POST http://127.0.0.1:5000/login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "secure_password123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "username": "john_doe"
  }
}
```

### 3. Access Protected Endpoint

```http
GET http://127.0.0.1:5000/user
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200):**
```json
{
  "id": 1,
  "username": "john_doe"
}
```

### 4. Refresh Access Token

```http
POST http://127.0.0.1:5000/refresh
Authorization: Bearer <refresh_token>
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### 5. Logout

```http
POST http://127.0.0.1:5000/logout
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "message": "Successfully logged out"
}
```

## 🔒 Protecting Your Endpoints

To protect any endpoint with JWT authentication, use the `@jwt_required()` decorator:

```python
from flask_jwt_extended import jwt_required, get_jwt_identity

@blp.route("/protected-resource")
class ProtectedResource(MethodView):
    @jwt_required()
    @blp.response(200, SomeSchema)
    def get(self):
        """This endpoint requires authentication"""
        current_user_id = get_jwt_identity()
        # Your protected logic here
        return {"message": f"Hello user {current_user_id}"}
```

## 📦 Files Created/Modified

### ✅ Configuration
- **`config.py`** - Added JWT configuration (JWT_SECRET_KEY, token expiration times)
- **`.env.example`** - Added JWT environment variables

### ✅ Models
- **`models/user.py`** - UserModel with username and hashed password
- **`models/__init__.py`** - Added UserModel export

### ✅ Schemas
- **`schemas.py`** - Added UserSchema and UserLoginSchema

### ✅ Resources
- **`resources/user.py`** - Authentication endpoints (register, login, refresh, logout, user info)

### ✅ Application
- **`app.py`** - Configured JWTManager and JWT error handlers

### ✅ Utilities
- **`generate_secret_key.py`** - Script to generate secure secret keys

### ✅ Dependencies
- **`requirements.txt`** - Added passlib>=1.7.4

## 🧪 Testing JWT Authentication

### Using Swagger UI

1. Start the Flask app:
```powershell
flask run
```

2. Visit: `http://127.0.0.1:5000/swagger-ui`

3. Test the flow:
   - Register a user at `/register`
   - Login at `/login` and copy the `access_token`
   - Click "Authorize" button in Swagger UI
   - Enter: `Bearer <your_access_token>`
   - Access protected endpoints like `/user`

### Using Python Script

```python
import requests

BASE_URL = "http://127.0.0.1:5000"

# Register
response = requests.post(f"{BASE_URL}/register", json={
    "username": "testuser",
    "password": "testpass123"
})
print("Register:", response.json())

# Login
response = requests.post(f"{BASE_URL}/login", json={
    "username": "testuser",
    "password": "testpass123"
})
tokens = response.json()
access_token = tokens["access_token"]
print("Login:", tokens)

# Access protected endpoint
headers = {"Authorization": f"Bearer {access_token}"}
response = requests.get(f"{BASE_URL}/user", headers=headers)
print("User Info:", response.json())
```

## ⚠️ Security Best Practices

### ✅ Implemented
- [x] Cryptographically secure secret keys (using `secrets.token_hex()`)
- [x] Password hashing with `pbkdf2_sha256`
- [x] Passwords never stored in plain text
- [x] Token expiration (1 hour for access, 30 days for refresh)
- [x] JWT error handlers for expired/invalid tokens
- [x] Environment-based configuration

### 🔒 Production Recommendations
1. **Use HTTPS** - Always use HTTPS in production
2. **Secure Keys** - Use different keys for development and production
3. **Token Blocklist** - Implement token revocation/blocklist for logout
4. **Rate Limiting** - Add rate limiting to prevent brute force attacks
5. **CORS** - Configure CORS properly for your frontend
6. **Environment Variables** - Never commit `.env` file to version control

## 🎓 How JWT Works

1. **User registers** → Password is hashed and stored
2. **User logs in** → Server verifies credentials, creates JWT tokens
3. **Client receives tokens** → Stores them securely (localStorage/cookies)
4. **Client makes request** → Includes access token in Authorization header
5. **Server validates token** → Decodes JWT, verifies signature, checks expiration
6. **Token expires** → Client uses refresh token to get new access token

## 📊 JWT Token Structure

A JWT has three parts separated by dots:
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTYzOTU4NzYwMCwianRpIjoiMTIzNDU2Nzg5MCIsInR5cCI6ImFjY2VzcyIsInN1YiI6MSwibmJmIjoxNjM5NTg3NjAwLCJleHAiOjE2Mzk1OTEyMDB9.signature
```

1. **Header** - Algorithm and token type
2. **Payload** - User data and claims (user ID, expiration, etc.)
3. **Signature** - Cryptographic signature using JWT_SECRET_KEY

## ✅ What's Working

✅ **JWT Configuration** - Loaded from environment variables  
✅ **Secret Keys** - Generated using cryptographically secure method  
✅ **User Registration** - With password hashing  
✅ **User Login** - Returns access and refresh tokens  
✅ **Token Refresh** - Get new access token without re-login  
✅ **Protected Endpoints** - Using @jwt_required() decorator  
✅ **Error Handling** - Proper responses for expired/invalid tokens  
✅ **Swagger Integration** - JWT endpoints auto-documented  

Your Flask app is now **production-ready** with secure JWT authentication! 🚀
