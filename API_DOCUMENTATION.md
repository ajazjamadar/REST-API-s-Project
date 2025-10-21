# API Documentation - Stores REST API

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Virtual environment activated

### Installation & Setup

1. **Activate Virtual Environment**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install Dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Environment Configuration**
   - The `.env` file is already configured with secure keys
   - Modify settings in `.env` if needed

4. **Run the Application**
   ```powershell
   python -m flask run
   ```

5. **Access API Documentation**
   - Swagger UI: http://127.0.0.1:5000/swagger-ui
   - Health Check: http://127.0.0.1:5000/health

---

## 🔐 Authentication Flow

### 1. Register a New User
```http
POST /register
Content-Type: application/json

{
  "username": "john_doe",
  "password": "SecurePassword123",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "full_name": "John Doe",
  "is_active": true,
  "is_admin": false,
  "created_at": "2025-10-21T10:30:00",
  "updated_at": "2025-10-21T10:30:00"
}
```

### 2. Login to Get Tokens
```http
POST /login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "SecurePassword123"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "is_admin": false
  }
}
```

### 3. Use Access Token for Protected Endpoints
Add this header to all protected requests:
```
Authorization: Bearer <your_access_token>
```

### 4. Refresh Expired Access Token
```http
POST /refresh
Authorization: Bearer <your_refresh_token>
```

**Response (200 OK):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 5. Logout (Revoke Tokens)

**Logout Access Token:**
```http
POST /logout
Authorization: Bearer <your_access_token>
```

**Response (200 OK):**
```json
{
  "message": "Access token successfully revoked"
}
```

**Logout Refresh Token:**
```http
POST /logout/refresh
Authorization: Bearer <your_refresh_token>
```

**Response (200 OK):**
```json
{
  "message": "Refresh token successfully revoked"
}
```

> **Note:** After logout, the token is added to a blocklist and can no longer be used. Always logout both access and refresh tokens for complete session termination.

---

## 📚 API Endpoints

### 🔓 Public Endpoints (No Authentication Required)

#### User Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Register a new user |
| POST | `/login` | Login and get tokens |
| GET | `/health` | Health check |

#### Browse Data (Read-Only)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/store` | List all stores |
| GET | `/store/<id>` | Get store by ID |
| GET | `/item` | List all items |
| GET | `/item/<id>` | Get item by ID |
| GET | `/store/<id>/item` | Get items in a store |
| GET | `/store/<id>/tag` | Get tags in a store |
| GET | `/tag/<id>` | Get tag by ID |
| GET | `/item/<id>/tag` | Get tags for an item |

---

### 🔒 Protected Endpoints (JWT Required)

#### User Operations
| Method | Endpoint | Description | Fresh Token |
|--------|----------|-------------|-------------|
| POST | `/refresh` | Refresh access token | No (refresh token) |
| POST | `/logout` | Logout access token | No |
| POST | `/logout/refresh` | Logout refresh token | No (refresh token) |
| GET | `/user` | Get current user info | No |
| PUT | `/user` | Update current user | Yes (for password/email) |
| DELETE | `/user` | Delete current user | No |
| GET | `/users` | List all users (public info) | No |
| GET | `/me/claims` | View your JWT claims | No |
| GET | `/user/<id>` | Get user by ID (public info) | No |

#### Store Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/store` | Create new store |
| DELETE | `/store/<id>` | Delete store |

#### Item Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/item` | Create new item |
| PUT | `/item/<id>` | Update item |
| DELETE | `/item/<id>` | Delete item |

#### Tag Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/store/<id>/tag` | Create tag in store |
| PUT | `/tag/<id>` | Update tag |
| DELETE | `/tag/<id>` | Delete tag |
| POST | `/item/<id>/tag/<tag_id>` | Link tag to item |
| DELETE | `/item/<id>/tag/<tag_id>` | Unlink tag from item |

---

### 🔐 Admin-Only Endpoints (Requires `is_admin: true`)

#### User Administration
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/users` | List all users (full details) |
| DELETE | `/user/<id>` | Delete any user by ID |
| POST | `/user/<id>/toggle-admin` | Toggle user admin status |
| POST | `/user/<id>/toggle-active` | Toggle user active status |

#### Token Blocklist Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/blocklist` | View blocklist statistics |
| POST | `/admin/blocklist/clear` | Clear all revoked tokens |

> **Note:** Admin users are created using `python create_admin.py`

---

## 🛠️ Example Usage

### Using cURL

**Register:**
```bash
curl -X POST http://127.0.0.1:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"Test123","email":"test@example.com"}'
```

**Login:**
```bash
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"Test123"}'
```

**Create Item (Protected):**
```bash
curl -X POST http://127.0.0.1:5000/item \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"name":"Laptop","price":999.99,"store_id":1}'
```

**Logout:**
```bash
# Logout access token
curl -X POST http://127.0.0.1:5000/logout \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Logout refresh token
curl -X POST http://127.0.0.1:5000/logout/refresh \
  -H "Authorization: Bearer YOUR_REFRESH_TOKEN"
```

**Admin - View Blocklist:**
```bash
curl -X GET http://127.0.0.1:5000/admin/blocklist \
  -H "Authorization: Bearer YOUR_ADMIN_ACCESS_TOKEN"
```

### Using Swagger UI

1. Visit: http://127.0.0.1:5000/swagger-ui
2. Click **POST /login** and enter credentials
3. Copy the `access_token` from response
4. Click **🔓 Authorize** button (top right)
5. Paste token (without "Bearer" prefix)
6. Click **Authorize** then **Close**
7. All protected endpoints now include the token automatically

---

## ⚠️ Error Responses

### 401 Unauthorized - Missing Token
```json
{
  "message": "Authentication required. Please login to get an access token.",
  "error": "authorization_required",
  "hint": "Use POST /login with your credentials to obtain a token"
}
```

**Solution:** Login and include `Authorization: Bearer <token>` header

### 401 Unauthorized - Expired Token
```json
{
  "message": "The token has expired. Please refresh your token or login again.",
  "error": "token_expired",
  "hint": "Use POST /refresh with your refresh_token to get a new access_token"
}
```

**Solution:** Use `/refresh` endpoint with your refresh_token

### 401 Unauthorized - Revoked Token
```json
{
  "message": "The token has been revoked. Please login again.",
  "error": "token_revoked",
  "hint": "This token was logged out. Use POST /login to get a new token"
}
```

**Solution:** Token was logged out via `/logout`. Login again to get a new token.

### 401 Unauthorized - Invalid Token
```json
{
  "message": "Invalid token. Signature verification failed.",
  "error": "invalid_token",
  "hint": "Please login again to get a valid token"
}
```

**Solution:** Login again to get a new token

### 403 Forbidden - Account Disabled
```json
{
  "message": "Account is disabled",
  "error": "forbidden"
}
```

**Solution:** Contact administrator

### 404 Not Found
```json
{
  "message": "Resource not found",
  "error": "..."
}
```

### 409 Conflict
```json
{
  "message": "A user with that username already exists",
  "error": "conflict"
}
```

---

## 🔑 Token Information

### Access Token
- **Lifespan:** 1 hour (3600 seconds)
- **Purpose:** Access protected endpoints
- **Header:** `Authorization: Bearer <access_token>`

### Refresh Token
- **Lifespan:** 30 days (2592000 seconds)
- **Purpose:** Get new access tokens without re-login
- **Endpoint:** POST /refresh
- **Header:** `Authorization: Bearer <refresh_token>`

### Custom JWT Claims
Tokens include these additional claims:
- `is_admin`: Boolean indicating admin status
- `username`: User's username

---

## 📊 Database Schema

### Users
- `id` (Integer, Primary Key)
- `username` (String, Unique, Indexed)
- `email` (String, Unique, Indexed, Optional)
- `password` (String, Hashed)
- `first_name` (String, Optional)
- `last_name` (String, Optional)
- `is_active` (Boolean, Default: True)
- `is_admin` (Boolean, Default: False)
- `created_at` (DateTime)
- `updated_at` (DateTime)
- `last_login` (DateTime)

### Stores
- `id` (Integer, Primary Key)
- `name` (String, Unique)

### Items
- `id` (Integer, Primary Key)
- `name` (String)
- `price` (Float)
- `store_id` (Integer, Foreign Key → Stores)

### Tags
- `id` (Integer, Primary Key)
- `name` (String)
- `store_id` (Integer, Foreign Key → Stores)

### Item-Tags (Many-to-Many)
- `item_id` (Integer, Foreign Key → Items)
- `tag_id` (Integer, Foreign Key → Tags)

---

## 🧪 Testing

### Run Tests
```powershell
pytest
pytest -v                          # Verbose
pytest --cov=. --cov-report=html   # With coverage
```

### Sample Data Scripts
```powershell
# Insert sample stores and items
python insert_sample_data.py

# Insert sample tags
python insert_sample_tags.py

# Link items to tags
python link_items_tags.py
```

---

## 🔒 Security Best Practices

1. **Never commit `.env` file** - Contains secret keys
2. **Use HTTPS in production** - Encrypt token transmission
3. **Rotate secrets regularly** - Generate new keys periodically
4. **Validate all inputs** - Marshmallow schemas handle this
5. **Use fresh tokens** - For sensitive operations
6. **Implement rate limiting** - Prevent brute force attacks
7. **Enable CORS carefully** - Only allow trusted origins

---

## 🐛 Troubleshooting

### App won't start
- Check if `.env` file exists
- Verify `SECRET_KEY` and `JWT_SECRET_KEY` are set
- Activate virtual environment first

### 401 errors on all requests
- Verify you're including the `Authorization` header
- Check token hasn't expired (1 hour default)
- Ensure format is: `Bearer <token>` (note the space)

### Database errors
- Delete `instance/data.db` and restart app
- Run migrations if you changed models

### Import errors
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version` (need 3.10+)

---

## 📝 Configuration

Edit `.env` file to customize:

```env
# Increase token lifespan
JWT_ACCESS_TOKEN_EXPIRES=7200        # 2 hours

# Enable CORS for frontend
CORS_ORIGINS=http://localhost:3000

# Change database
DATABASE_URL=postgresql://user:pass@localhost/dbname
```

---

## 🚀 Deployment

### Production Checklist
- [ ] Set `FLASK_ENV=production` in `.env`
- [ ] Generate new `SECRET_KEY` and `JWT_SECRET_KEY`
- [ ] Use production database (PostgreSQL recommended)
- [ ] Enable HTTPS
- [ ] Set up proper CORS origins
- [ ] Configure rate limiting
- [ ] Set up logging
- [ ] Use Gunicorn/uWSGI instead of Flask dev server
- [ ] Implement token blocklist for logout
- [ ] Set up monitoring and alerts

---

## 📞 Support

For issues or questions:
1. Check this documentation
2. Review the Swagger UI at `/swagger-ui`
3. Check server logs
4. Review the code in `resources/` directory

---

**Version:** v1  
**Last Updated:** October 21, 2025
