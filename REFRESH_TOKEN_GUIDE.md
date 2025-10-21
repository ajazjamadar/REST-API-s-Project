# 🔄 JWT Refresh Token Implementation Guide

## Overview

This document explains the JWT refresh token system implemented in the Flask REST API. Refresh tokens allow users to obtain new access tokens without re-entering their credentials, providing a seamless user experience while maintaining security.

---

## 🎯 Why Refresh Tokens?

### The Problem
- **Access tokens** expire quickly (1 hour) for security
- Forcing users to login every hour is bad UX
- Long-lived access tokens are a security risk

### The Solution
- **Short-lived access tokens** (1 hour) for API access
- **Long-lived refresh tokens** (30 days) to get new access tokens
- Best of both worlds: security + convenience

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                 TOKEN LIFECYCLE                         │
└─────────────────────────────────────────────────────────┘

1. User logs in with password
   ↓
2. Server creates TWO tokens:
   - Access Token (fresh=True, expires in 1 hour)
   - Refresh Token (expires in 30 days)
   ↓
3. User makes API requests with access token
   ↓
4. After 1 hour, access token expires
   ↓
5. User sends refresh token to /refresh endpoint
   ↓
6. Server creates new access token (fresh=False, expires in 1 hour)
   ↓
7. User continues making API requests
   ↓
8. Repeat steps 4-7 for up to 30 days
   ↓
9. After 30 days, refresh token expires
   ↓
10. User must login again with password
```

---

## 🔑 Token Types Explained

### Access Token
- **Purpose:** Access protected API endpoints
- **Lifespan:** 1 hour (3600 seconds)
- **Fresh:** Yes (from login) or No (from refresh)
- **Usage:** Include in Authorization header for every request
- **Revocation:** Can be revoked via `/logout`

### Refresh Token
- **Purpose:** Obtain new access tokens
- **Lifespan:** 30 days (2,592,000 seconds)
- **Fresh:** N/A (only used for refreshing)
- **Usage:** Send to `/refresh` endpoint when access token expires
- **Revocation:** Can be revoked via `/logout/refresh`

---

## 🛣️ API Endpoints

### 1. Login - Get Both Tokens

```http
POST /login
Content-Type: application/json

{
  "username": "testuser",
  "password": "testpassword"
}
```

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "full_name": "Test User",
    "is_admin": false
  }
}
```

**Token Properties:**
- Access token: `fresh=True` (can do sensitive operations)
- Refresh token: Long-lived, for refreshing only

---

### 2. Refresh - Get New Access Token

```http
POST /refresh
Authorization: Bearer <your_refresh_token>
```

**Important:** Use the **refresh token**, NOT the access token!

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Token Properties:**
- New access token: `fresh=False` (cannot do sensitive operations)
- Original refresh token: Still valid, not rotated by default

**Implementation Details:**
```python
@jwt_required(refresh=True)
def post(self):
    # Validates:
    # 1. Refresh token is valid
    # 2. Refresh token not expired
    # 3. Refresh token not revoked
    # 4. User still exists
    # 5. User account is active
    
    current_user_id = get_jwt_identity()
    user = UserModel.query.get(current_user_id)
    
    if not user or not user.is_active:
        abort(403, message="Account is disabled")
    
    # Create new access token (non-fresh)
    new_access_token = create_access_token(
        identity=current_user_id,
        fresh=False  # ← Important: Not fresh!
    )
    
    return {"access_token": new_access_token}
```

---

### 3. Logout Refresh Token

```http
POST /logout/refresh
Authorization: Bearer <your_refresh_token>
```

**Response (200):**
```json
{
  "message": "Refresh token successfully revoked"
}
```

**What happens:**
1. Refresh token JTI is added to blocklist
2. Token can no longer be used to refresh
3. User must login again to get new tokens

---

## 🔒 Fresh vs Non-Fresh Tokens

### Fresh Tokens (fresh=True)

**How to get:**
- Login with username + password

**What they can do:**
- ✅ All regular API operations
- ✅ Change password
- ✅ Change email
- ✅ Other sensitive operations

**Why it matters:**
Ensures user recently proved their identity with password

---

### Non-Fresh Tokens (fresh=False)

**How to get:**
- Use refresh token at `/refresh` endpoint

**What they can do:**
- ✅ Most API operations (GET, POST, PUT, DELETE)
- ❌ Change password
- ❌ Change email
- ❌ Other operations requiring `@jwt_required(fresh=True)`

**Why it matters:**
User hasn't entered password recently, so can't do sensitive operations

---

### Example: Password Change Requires Fresh Token

```python
@blp.route("/user")
class UserProfile(MethodView):
    @jwt_required(fresh=True)  # ← Requires fresh token!
    def put(self, user_data):
        """Update user profile (requires fresh token)"""
        # Only works with tokens from login
        # Tokens from /refresh will be rejected
```

**User Flow:**
1. User logs in → gets fresh token
2. User changes password → ✅ Works
3. Token expires, user refreshes → gets non-fresh token
4. User tries to change password → ❌ Rejected (401)
5. User must login again → gets fresh token
6. User changes password → ✅ Works

---

## ⚙️ Configuration

### Environment Variables (.env)

```env
# Access token expires in 1 hour
JWT_ACCESS_TOKEN_EXPIRES=3600

# Refresh token expires in 30 days
JWT_REFRESH_TOKEN_EXPIRES=2592000

# JWT secret key (must be secure!)
JWT_SECRET_KEY=your-secure-secret-key-here
```

### Config File (config.py)

```python
class Config:
    # Token lifespans
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 3600))
    JWT_REFRESH_TOKEN_EXPIRES = int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", 2592000))
    
    # Token locations
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_NAME = "Authorization"
    JWT_HEADER_TYPE = "Bearer"
    
    # JSON keys for tokens
    JWT_REFRESH_JSON_KEY = "refresh_token"
    JWT_ACCESS_JSON_KEY = "access_token"
```

---

## 🔐 Security Features

### 1. User Validation on Refresh

Every refresh request validates:
- ✅ User still exists in database
- ✅ User account is active (not disabled)
- ✅ Refresh token not expired
- ✅ Refresh token not revoked (not in blocklist)

**Code:**
```python
user = UserModel.query.get(current_user_id)
if not user or not user.is_active:
    abort(403, message="Account is disabled")
```

### 2. Token Revocation (Blocklist)

Refresh tokens can be revoked:
```python
# User logs out refresh token
POST /logout/refresh

# Server adds refresh token JTI to blocklist
jti = get_jwt()["jti"]
add_token_to_blocklist(jti)

# Future refresh attempts fail with 401
```

### 3. Separate Token Types

Access and refresh tokens have different purposes:
```python
# Access token can access /user endpoint
@jwt_required()  # Accepts access tokens
def get(self):
    return current_user_data

# Refresh token can ONLY access /refresh endpoint
@jwt_required(refresh=True)  # Accepts ONLY refresh tokens
def post(self):
    return new_access_token
```

### 4. Fresh Token Protection

Sensitive operations require fresh tokens:
```python
@jwt_required(fresh=True)  # Must be from login, not refresh
def put(self, user_data):
    # Change password
    # Change email
    # Delete account
```

---

## 🚀 Optional: Token Rotation

**What is it?**
Issue a new refresh token on each refresh, revoke the old one.

**Benefits:**
- ✅ Enhanced security
- ✅ Detect refresh token theft
- ✅ Limit damage from stolen tokens

**How to enable:**

Uncomment this code in `resources/user.py`:

```python
@blp.route("/refresh")
class TokenRefresh(MethodView):
    @jwt_required(refresh=True)
    def post(self):
        current_user_id = get_jwt_identity()
        user = UserModel.query.get(current_user_id)
        
        if not user or not user.is_active:
            abort(403, message="Account is disabled")
        
        # Create new access token
        new_access_token = create_access_token(identity=current_user_id, fresh=False)
        
        # 🔄 TOKEN ROTATION - Uncomment below:
        refresh_jti = get_jwt()["jti"]
        add_token_to_blocklist(refresh_jti)  # Revoke old refresh token
        new_refresh_token = create_refresh_token(identity=current_user_id)
        
        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token  # Send new refresh token
        }
```

**Client must:**
- Store the new refresh token
- Use new refresh token for next refresh
- Discard old refresh token

---

## 🧪 Testing

### Test Script: `test_refresh_token.py`

```powershell
# Start Flask server
flask run

# Run refresh token tests
python test_refresh_token.py
```

### Manual Testing with cURL

```bash
# 1. Login
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpassword"}'

# Save the tokens:
# ACCESS_TOKEN=eyJ0eXAiOiJKV1Qi...
# REFRESH_TOKEN=eyJ0eXAiOiJKV1Qi...

# 2. Use access token
curl http://127.0.0.1:5000/user \
  -H "Authorization: Bearer $ACCESS_TOKEN"

# 3. Wait for expiry or when token expires, use refresh token
curl -X POST http://127.0.0.1:5000/refresh \
  -H "Authorization: Bearer $REFRESH_TOKEN"

# Save new access token:
# NEW_ACCESS_TOKEN=eyJ0eXAiOiJKV1Qi...

# 4. Use new access token
curl http://127.0.0.1:5000/user \
  -H "Authorization: Bearer $NEW_ACCESS_TOKEN"

# 5. Logout refresh token
curl -X POST http://127.0.0.1:5000/logout/refresh \
  -H "Authorization: Bearer $REFRESH_TOKEN"

# 6. Try to refresh again (should fail)
curl -X POST http://127.0.0.1:5000/refresh \
  -H "Authorization: Bearer $REFRESH_TOKEN"
# Error: "The token has been revoked"
```

---

## 💡 Best Practices

### Client-Side Implementation

**Store tokens securely:**
```javascript
// ✅ Good: HttpOnly cookies (if using cookie-based JWTs)
// ✅ Good: Secure storage (mobile apps)
// ⚠️ Acceptable: localStorage (web apps, with XSS protection)
// ❌ Bad: Regular cookies without HttpOnly
// ❌ Bad: URL parameters

// Example localStorage implementation
localStorage.setItem('access_token', response.access_token);
localStorage.setItem('refresh_token', response.refresh_token);
```

**Automatic token refresh:**
```javascript
// Intercept 401 errors, try refresh
axios.interceptors.response.use(
  response => response,
  async error => {
    if (error.response?.status === 401) {
      // Try to refresh
      const refreshToken = localStorage.getItem('refresh_token');
      const response = await axios.post('/refresh', {}, {
        headers: { Authorization: `Bearer ${refreshToken}` }
      });
      
      // Save new access token
      localStorage.setItem('access_token', response.data.access_token);
      
      // Retry original request
      return axios(error.config);
    }
    return Promise.reject(error);
  }
);
```

**Complete logout:**
```javascript
async function logout() {
  const accessToken = localStorage.getItem('access_token');
  const refreshToken = localStorage.getItem('refresh_token');
  
  // Revoke both tokens
  await axios.post('/logout', {}, {
    headers: { Authorization: `Bearer ${accessToken}` }
  });
  
  await axios.post('/logout/refresh', {}, {
    headers: { Authorization: `Bearer ${refreshToken}` }
  });
  
  // Clear from storage
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
  
  // Redirect
  window.location.href = '/login';
}
```

---

## 📊 Token Comparison

| Feature | Access Token | Refresh Token |
|---------|-------------|---------------|
| **Lifespan** | 1 hour | 30 days |
| **Can access API** | ✅ Yes | ❌ No |
| **Can refresh** | ❌ No | ✅ Yes |
| **Fresh available** | ✅ Yes (from login) | ❌ N/A |
| **Revocable** | ✅ Yes (`/logout`) | ✅ Yes (`/logout/refresh`) |
| **Use after expiry** | ❌ No | ❌ No |
| **Rotation available** | ❌ No | ✅ Yes (optional) |

---

## ⚠️ Common Errors

### 401 - Token Expired
```json
{
  "message": "The token has expired. Please refresh your token or login again.",
  "error": "token_expired",
  "hint": "Use POST /refresh with your refresh_token to get a new access_token"
}
```
**Solution:** Use `/refresh` endpoint with refresh token

---

### 401 - Token Revoked
```json
{
  "message": "The token has been revoked. Please login again.",
  "error": "token_revoked",
  "hint": "This token was invalidated when you logged out"
}
```
**Solution:** Login again to get new tokens

---

### 401 - Fresh Token Required
```json
{
  "message": "The token is not fresh",
  "error": "fresh_token_required"
}
```
**Solution:** Login again (refresh tokens create non-fresh access tokens)

---

### 403 - Account Disabled
```json
{
  "message": "Account is disabled. Cannot refresh token."
}
```
**Solution:** Contact administrator to re-enable account

---

## 🎓 Advanced Topics

### Token Fingerprinting

Add client fingerprint to tokens for extra security:

```python
from flask import request

@blp.route("/login")
def post(self):
    # Create fingerprint
    fingerprint = f"{request.remote_addr}:{request.user_agent}"
    
    # Add to token claims
    access_token = create_access_token(
        identity=user.id,
        additional_claims={"fingerprint": fingerprint}
    )
```

### Sliding Window Refresh

Extend refresh token lifespan on each use:

```python
# In /refresh endpoint
new_refresh_token = create_refresh_token(identity=user.id)
old_refresh_jti = get_jwt()["jti"]
add_token_to_blocklist(old_refresh_jti)

return {
    "access_token": new_access_token,
    "refresh_token": new_refresh_token  # Extended lifespan
}
```

### Refresh Token Families

Track token families for reuse detection:

```python
# On login, create family
family_id = str(uuid.uuid4())
refresh_token = create_refresh_token(
    identity=user.id,
    additional_claims={"family": family_id}
)

# On refresh, check if token reused
# If yes, revoke entire family
```

---

## 📚 Related Documentation

- [LOGOUT_AND_BLOCKLIST.md](./LOGOUT_AND_BLOCKLIST.md) - Token revocation
- [JWT_IMPLEMENTATION_SUMMARY.md](./JWT_IMPLEMENTATION_SUMMARY.md) - JWT features
- [JWT_CLAIMS_AND_AUTHORIZATION.md](./JWT_CLAIMS_AND_AUTHORIZATION.md) - Claims & auth
- [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) - Complete API reference

---

## 🎯 Quick Reference

### Get Tokens
```http
POST /login → access_token + refresh_token
```

### Use Access Token
```http
GET/POST/PUT/DELETE /endpoint
Authorization: Bearer <access_token>
```

### Refresh Access Token
```http
POST /refresh
Authorization: Bearer <refresh_token>
→ New access_token
```

### Logout
```http
POST /logout → Revoke access token
POST /logout/refresh → Revoke refresh token
```

---

**Implementation Complete! 🎉**

Your refresh token system is production-ready with:
- ✅ Automatic token refresh
- ✅ Fresh/non-fresh token distinction
- ✅ User validation on refresh
- ✅ Token revocation support
- ✅ Optional token rotation
- ✅ Comprehensive error handling

Test it now with `python test_refresh_token.py`!
