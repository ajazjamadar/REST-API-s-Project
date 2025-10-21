# 🚀 Quick Reference Card

## Start Server
```powershell
.\.venv\Scripts\Activate.ps1
python -m flask run
```
**URL:** http://127.0.0.1:5000  
**Swagger:** http://127.0.0.1:5000/swagger-ui

---

## 🔐 Authentication Flow

### 1️⃣ Register
```http
POST /register
{
  "username": "testuser",
  "password": "Test123",
  "email": "test@example.com"
}
```

### 2️⃣ Login
```http
POST /login
{
  "username": "testuser",
  "password": "Test123"
}
```
**Response:** Copy `access_token`

### 3️⃣ Use Token
**Header:** `Authorization: Bearer <access_token>`

### 4️⃣ Refresh (when expired)
```http
POST /refresh
Authorization: Bearer <refresh_token>
```

### 5️⃣ Logout
```http
# Logout access token
POST /logout
Authorization: Bearer <access_token>

# Logout refresh token
POST /logout/refresh
Authorization: Bearer <refresh_token>
```

---

## 📝 Quick Examples

### Create Store (Protected)
```http
POST /store
Authorization: Bearer <token>
{
  "name": "Electronics Store"
}
```

### Create Item (Protected)
```http
POST /item
Authorization: Bearer <token>
{
  "name": "Laptop",
  "price": 999.99,
  "store_id": 1
}
```

### Create Tag (Protected)
```http
POST /store/1/tag
Authorization: Bearer <token>
{
  "name": "Premium"
}
```

### Link Tag to Item (Protected)
```http
POST /item/1/tag/1
Authorization: Bearer <token>
```

### Get All Items (Public)
```http
GET /item
(No authorization needed)
```

---

## 🔑 Token Info

| Token Type | Lifespan | Usage |
|------------|----------|-------|
| Access Token | 1 hour | Access protected endpoints |
| Refresh Token | 30 days | Get new access token |

---

## ⚠️ Common Errors

### 401 - No Token
**Problem:** Missing Authorization header  
**Solution:** Add `Authorization: Bearer <token>`

### 401 - Expired
**Problem:** Token expired (1 hour)  
**Solution:** Use POST /refresh with refresh_token

### 401 - Revoked
**Problem:** Token was logged out  
**Solution:** Login again with POST /login

### 401 - Invalid
**Problem:** Bad token signature  
**Solution:** Login again

### 409 - Conflict
**Problem:** Username/email already exists  
**Solution:** Use different username/email

---

## 🛠️ Swagger UI Steps

1. Visit http://127.0.0.1:5000/swagger-ui
2. Click **POST /login**
3. Enter credentials
4. Copy `access_token`
5. Click **🔓 Authorize** (top right)
6. Paste token (without "Bearer")
7. Click **Authorize** → **Close**
8. Now use any protected endpoint!

---

## 📊 Endpoint Categories

### Public (11)
- Authentication: /register, /login
- Browse: /store, /item, /tag, etc.
- Health: /health

### Protected (16)
- User: /user, /users, /refresh, /logout, /logout/refresh, /me/claims
- Store: POST/PUT/DELETE
- Item: POST/PUT/DELETE
- Tag: POST/PUT/DELETE, link/unlink

### Admin-Only (6)
- User Management: /admin/users, /user/<id>, toggle-admin, toggle-active
- Blocklist: /admin/blocklist, /admin/blocklist/clear

---

## 🗄️ Database

**Location:** `instance/data.db`  
**Type:** SQLite  
**Auto-created:** Yes

**To reset:**
```powershell
Remove-Item instance\data.db
# Restart server
```

---

## 🔧 Configuration

**File:** `.env`

```env
SECRET_KEY=<secure-key>
JWT_SECRET_KEY=<jwt-key>
FLASK_ENV=development
JWT_ACCESS_TOKEN_EXPIRES=3600
JWT_REFRESH_TOKEN_EXPIRES=2592000
```

**Generate new keys:**
```powershell
python generate_secret_key.py
```

---

## 📚 Documentation

| File | Description |
|------|-------------|
| README.md | Project overview |
| API_DOCUMENTATION.md | Complete API guide |
| JWT_IMPLEMENTATION_SUMMARY.md | JWT features overview |
| JWT_CLAIMS_AND_AUTHORIZATION.md | Claims & authorization |
| LOGOUT_AND_BLOCKLIST.md | Logout system guide |
| PROJECT_CHECKLIST.md | Feature checklist |
| PROJECT_IMPROVEMENTS.md | What was improved |
| QUICK_REFERENCE.md | This file |

---

## 🧪 Testing

```powershell
# Run all tests
pytest -v

# Sample data
python insert_sample_data.py
python insert_sample_tags.py
python link_items_tags.py
```

---

## 🐛 Troubleshooting

**App won't start:**
- Check .env file exists
- Activate virtual environment
- Run: `pip install -r requirements.txt`

**401 on protected endpoints:**
- Login first
- Use Authorize button in Swagger
- Check token not expired

**Database errors:**
- Delete instance/data.db
- Restart server

---

## 💡 Pro Tips

1. **Use Swagger UI** for easy testing
2. **Save tokens** from login response
3. **Refresh before expiry** to avoid re-login
4. **Check /health** to verify server status
5. **Read error messages** - they include hints!

---

## 📞 Help

**Check these in order:**
1. This quick reference
2. API_DOCUMENTATION.md
3. Swagger UI at /swagger-ui
4. Error messages (include hints!)
5. README.md

---

## 🎯 Common Tasks

### Add a new store with items
1. Login → get token
2. POST /store (create store)
3. POST /item (add items to store)
4. POST /store/{id}/tag (add tags)
5. POST /item/{id}/tag/{tag_id} (link tags)

### Manage your profile
1. Login → get token
2. GET /user (view profile)
3. PUT /user (update profile)
4. POST /logout (logout access token)
5. POST /logout/refresh (logout refresh token)

### Admin tasks
1. Login as admin (python create_admin.py)
2. GET /admin/users (view all users)
3. POST /user/<id>/toggle-admin (make user admin)
4. GET /admin/blocklist (view revoked tokens)
5. POST /admin/blocklist/clear (clear blocklist)

### Browse public data
1. GET /store (all stores)
2. GET /item (all items)
3. GET /store/{id}/item (store items)
4. No token needed!

---

**Quick Start:** Login → Authorize → Use APIs!  
**URL:** http://127.0.0.1:5000/swagger-ui

---

*Last Updated: October 21, 2025*
