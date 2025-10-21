# 🚪 Logout & Token Blocklist Implementation

## Overview

This document explains the JWT token blocklist system implemented for proper logout functionality. When users log out, their tokens are added to a blocklist and can no longer be used, ensuring secure session termination.

---

## 🏗️ Architecture

### Components

1. **`blocklist.py`** - Token revocation storage and management
2. **`app.py`** - JWT callbacks for checking revoked tokens
3. **`resources/user.py`** - Logout endpoints and admin blocklist management

### How It Works

```
┌─────────────────────────────────────────────────────────────┐
│                     LOGOUT FLOW                             │
└─────────────────────────────────────────────────────────────┘

1. User sends POST /logout with access token
   ↓
2. Extract JTI (JWT ID) from token
   ↓
3. Add JTI to BLOCKLIST set
   ↓
4. Return success message
   ↓
5. Future requests with this token are rejected
   (token_in_blocklist_loader returns True)
```

### Token Identification

Each JWT token has a unique **JTI (JWT ID)** claim:
```python
{
  "jti": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",  # Unique token ID
  "sub": 1,                                        # User ID
  "iat": 1699999999,                              # Issued at
  "exp": 1700003599,                              # Expires at
  # ... other claims
}
```

The JTI is used to identify and revoke individual tokens.

---

## 📁 File: `blocklist.py`

### Purpose
Maintains an in-memory set of revoked token JTIs and provides functions to manage them.

### Key Components

```python
# Global blocklist storage
BLOCKLIST = set()

# Core functions
add_token_to_blocklist(jti)      # Revoke a token
is_token_revoked(jti)             # Check if token is revoked
remove_token_from_blocklist(jti)  # Un-revoke (rarely used)
get_blocklist_size()              # Count revoked tokens
clear_blocklist()                 # Clear all (admin only)
```

### Storage

- **Current:** In-memory Python `set()`
- **Pros:** Fast, simple, no dependencies
- **Cons:** Lost on server restart, not suitable for multi-instance deployments

### Production Considerations

⚠️ **For production use:**

```python
# Option 1: Redis (recommended)
import redis
BLOCKLIST = redis.Redis(host='localhost', port=6379, db=0)

def add_token_to_blocklist(jti):
    BLOCKLIST.sadd('blocklist', jti)

def is_token_revoked(jti):
    return BLOCKLIST.sismember('blocklist', jti)
```

```python
# Option 2: Database table
class RevokedToken(db.Model):
    jti = db.Column(db.String(36), primary_key=True)
    revoked_at = db.Column(db.DateTime, default=datetime.utcnow)
```

---

## 🔧 File: `app.py` - JWT Callbacks

### 1. Check if Token is Revoked

```python
@jwt.token_in_blocklist_loader
def check_if_token_revoked(jwt_header, jwt_payload):
    jti = jwt_payload["jti"]
    return is_token_revoked(jti)  # Returns True if in blocklist
```

**Called:** Every time a JWT is used  
**Effect:** Rejects tokens in the blocklist with 401 error

### 2. Handle Revoked Token Error

```python
@jwt.revoked_token_loader
def revoked_token_callback(jwt_header, jwt_payload):
    return {
        "message": "The token has been revoked. Please login again.",
        "error": "token_revoked",
        "hint": "This token was logged out. Use POST /login to get a new token"
    }, 401
```

**Called:** When a revoked token is detected  
**Effect:** Returns helpful error message to user

---

## 🛣️ API Endpoints

### User Logout Endpoints

#### 1. Logout Access Token
```http
POST /logout
Authorization: Bearer <access_token>
```

**What it does:**
- Extracts JTI from the access token
- Adds JTI to blocklist
- Token can no longer be used

**Response (200):**
```json
{
  "message": "Access token successfully revoked"
}
```

**Code:**
```python
@jwt_required()
def post(self):
    jti = get_jwt()["jti"]
    add_token_to_blocklist(jti)
    return {"message": "Access token successfully revoked"}
```

---

#### 2. Logout Refresh Token
```http
POST /logout/refresh
Authorization: Bearer <refresh_token>
```

**What it does:**
- Requires **refresh token** (not access token)
- Adds refresh token JTI to blocklist
- Prevents token refresh

**Response (200):**
```json
{
  "message": "Refresh token successfully revoked"
}
```

**Code:**
```python
@jwt_required(refresh=True)
def post(self):
    jti = get_jwt()["jti"]
    add_token_to_blocklist(jti)
    return {"message": "Refresh token successfully revoked"}
```

---

### Admin Blocklist Management

#### 3. View Blocklist Statistics
```http
GET /admin/blocklist
Authorization: Bearer <admin_access_token>
```

**What it does:**
- Shows number of revoked tokens
- Admin only (`@admin_required()`)

**Response (200):**
```json
{
  "blocklist_size": 42,
  "message": "Number of revoked tokens currently in blocklist"
}
```

---

#### 4. Clear Blocklist
```http
POST /admin/blocklist/clear
Authorization: Bearer <admin_access_token>
```

**What it does:**
- Removes all tokens from blocklist
- Admin only (`@admin_required()`)
- Returns count of tokens removed

**Response (200):**
```json
{
  "message": "Blocklist cleared successfully",
  "tokens_removed": 42
}
```

**⚠️ Warning:** This will allow all previously logged-out tokens to work again!

---

## 🧪 Testing

### Test Script: `test_logout.py`

Run the comprehensive test suite:

```powershell
# Make sure Flask is running
flask run

# Run the test script
python test_logout.py
```

### What it Tests

1. ✅ User login (get tokens)
2. ✅ Access protected endpoint with token
3. ✅ Logout access token
4. ✅ Attempt to use revoked access token (should fail)
5. ✅ Logout refresh token
6. ✅ Attempt to refresh with revoked token (should fail)
7. ✅ Admin view blocklist size
8. ✅ Admin clear blocklist
9. ✅ Verify blocklist is empty

### Manual Testing with cURL

```powershell
# 1. Login
$response = Invoke-RestMethod -Uri "http://127.0.0.1:5000/login" -Method POST -Body (@{username="testuser"; password="testpassword"} | ConvertTo-Json) -ContentType "application/json"
$token = $response.access_token
$refresh = $response.refresh_token

# 2. Use token (works)
Invoke-RestMethod -Uri "http://127.0.0.1:5000/user" -Headers @{Authorization="Bearer $token"}

# 3. Logout
Invoke-RestMethod -Uri "http://127.0.0.1:5000/logout" -Method POST -Headers @{Authorization="Bearer $token"}

# 4. Try to use token again (fails with 401)
Invoke-RestMethod -Uri "http://127.0.0.1:5000/user" -Headers @{Authorization="Bearer $token"}
# Error: "The token has been revoked. Please login again."

# 5. Logout refresh token
Invoke-RestMethod -Uri "http://127.0.0.1:5000/logout/refresh" -Method POST -Headers @{Authorization="Bearer $refresh"}
```

---

## 🔄 Complete Logout Flow

### Best Practice: Logout Both Tokens

```javascript
// Frontend logout function
async function logout() {
  const accessToken = localStorage.getItem('access_token');
  const refreshToken = localStorage.getItem('refresh_token');
  
  // Logout access token
  await fetch('/logout', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${accessToken}`
    }
  });
  
  // Logout refresh token
  await fetch('/logout/refresh', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${refreshToken}`
    }
  });
  
  // Clear from storage
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
  
  // Redirect to login
  window.location.href = '/login';
}
```

---

## 📊 Token Lifecycle

```
┌─────────────┐
│   LOGIN     │  User logs in
└─────┬───────┘
      │
      ▼
┌─────────────────────────────────────┐
│  TOKENS CREATED                     │
│  - Access Token (1 hour)            │
│  - Refresh Token (30 days)          │
│  Both have unique JTI               │
└─────┬───────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────┐
│  TOKENS USED                        │
│  - Make API requests                │
│  - Refresh when access expires      │
│  - JTI checked against blocklist    │
└─────┬───────────────────────────────┘
      │
      ▼
┌─────────────┐
│   LOGOUT    │  User logs out
└─────┬───────┘
      │
      ▼
┌─────────────────────────────────────┐
│  TOKENS REVOKED                     │
│  - JTI added to BLOCKLIST           │
│  - Future requests rejected         │
│  - User must login again            │
└─────────────────────────────────────┘
```

---

## 🎯 Key Features

✅ **Secure Logout**: Tokens are actually invalidated, not just deleted client-side  
✅ **Dual Token Support**: Separate endpoints for access and refresh tokens  
✅ **JTI-Based**: Uses standard JWT ID claim for identification  
✅ **Admin Management**: Admins can view and clear the blocklist  
✅ **Helpful Errors**: Clear messages guide users on what to do  
✅ **Fast Lookups**: In-memory set provides O(1) lookup time  
✅ **Production Ready**: Documented migration path to Redis/database  

---

## ⚙️ Configuration

### Environment Variables

Logout works with existing JWT configuration in `.env`:

```bash
JWT_ACCESS_TOKEN_EXPIRES=3600      # 1 hour
JWT_REFRESH_TOKEN_EXPIRES=2592000  # 30 days
JWT_SECRET_KEY=your-secret-key-here
```

### Automatic Cleanup (Optional Enhancement)

To remove expired tokens from blocklist:

```python
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler

def cleanup_expired_tokens():
    """Remove JTIs for expired tokens"""
    # Implementation depends on storage method
    # In-memory: Need to store expiration times
    # Redis: Use EXPIRE for automatic cleanup
    # Database: Delete WHERE revoked_at < NOW() - token_lifetime
    pass

scheduler = BackgroundScheduler()
scheduler.add_job(cleanup_expired_tokens, 'interval', hours=1)
scheduler.start()
```

---

## 🚀 Quick Reference

### Common Operations

```python
# Check if token is revoked
from blocklist import is_token_revoked
if is_token_revoked(jti):
    # Token is revoked

# Revoke a token
from blocklist import add_token_to_blocklist
add_token_to_blocklist(jti)

# Get blocklist size
from blocklist import get_blocklist_size
size = get_blocklist_size()

# Clear all (admin only!)
from blocklist import clear_blocklist
clear_blocklist()
```

### Endpoint Summary

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/logout` | POST | Access Token | Revoke access token |
| `/logout/refresh` | POST | Refresh Token | Revoke refresh token |
| `/admin/blocklist` | GET | Admin | View stats |
| `/admin/blocklist/clear` | POST | Admin | Clear all |

---

## 📚 Related Documentation

- [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) - Complete API reference
- [JWT_IMPLEMENTATION_SUMMARY.md](./JWT_IMPLEMENTATION_SUMMARY.md) - JWT features overview
- [JWT_CLAIMS_AND_AUTHORIZATION.md](./JWT_CLAIMS_AND_AUTHORIZATION.md) - Claims and authorization
- [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - Quick command reference

---

## 🎓 Learn More

### Why JTI Instead of Token String?

✅ **JTI (JWT ID):**
- Shorter (UUID format)
- Standard claim
- Designed for revocation
- Less memory usage

❌ **Full Token:**
- Very long string (hundreds of characters)
- Wastes memory
- Same result but inefficient

### Why Two Logout Endpoints?

Access and refresh tokens have different purposes:

- **Access Token**: Used for API requests (short-lived)
- **Refresh Token**: Used to get new access tokens (long-lived)

Logging out only the access token allows the user to get a new one. For complete logout, **both must be revoked**.

---

**Implementation Complete! 🎉**

The logout and blocklist system is fully functional and ready for use. Run `python test_logout.py` to verify!
