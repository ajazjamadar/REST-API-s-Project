# Flask REST API - Stores, Items & Tags with JWT Authentication

A production-ready REST API built with Flask, Flask-Smorest, and SQLAlchemy for managing stores, items, and tags with complete JWT authentication.

## ✨ Features

- ✅ **RESTful API** with Flask-Smorest
- ✅ **JWT Authentication** with Flask-JWT-Extended
- ✅ **Role-Based Authorization** - Admin and user roles
- ✅ **JWT Claims** - Custom claims (is_admin, username, email, etc.)
- ✅ **Fresh Token Protection** - For sensitive operations
- ✅ **Active User Validation** - Tokens auto-invalidate for deactivated users
- ✅ **SQLAlchemy ORM** with SQLite database
- ✅ **Data Validation** using Marshmallow schemas
- ✅ **Automatic Swagger/OpenAPI** documentation
- ✅ **Blueprint Architecture** - Modular and scalable
- ✅ **Password Hashing** with Passlib (PBKDF2-SHA256)
- ✅ **User Management** - Registration, login, profile
- ✅ **Many-to-Many Relationships** - Items ↔ Tags
- ✅ **One-to-Many Relationships** - Stores → Items, Stores → Tags
- ✅ **Environment Configuration** - Development/Production
- ✅ **Docker Support** - Ready for containerization
- ✅ **Comprehensive Error Handling** - Helpful error messages
- ✅ **Health Check Endpoint**

## 🛠️ Tech Stack

- **Flask 3.0+** - Web framework
- **Flask-Smorest** - REST API with OpenAPI support
- **Flask-SQLAlchemy** - Database ORM
- **Flask-JWT-Extended** - JWT authentication
- **Marshmallow 3.20+** - Serialization and validation
- **Passlib** - Password hashing
- **Python-dotenv** - Environment management
- **SQLite** - Database (easily swap for PostgreSQL/MySQL)

## 📁 Project Structure

```
py/
├── app.py                      # Application factory with JWT setup
├── config.py                   # Environment configurations
├── db.py                       # SQLAlchemy instance
├── schemas.py                  # Marshmallow validation schemas
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (not in git)
├── .env.example                # Environment template
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker compose setup
├── API_DOCUMENTATION.md        # Complete API documentation
├── models/                     # SQLAlchemy models
│   ├── __init__.py
│   ├── user.py                 # User model with authentication
│   ├── store.py                # Store model
│   ├── item.py                 # Item model
│   ├── tag.py                  # Tag model
│   └── item_tags.py            # Many-to-many association table
├── resources/                  # API blueprints (endpoints)
│   ├── __init__.py
│   ├── user.py                 # User auth endpoints
│   ├── store.py                # Store CRUD endpoints
│   ├── item.py                 # Item CRUD endpoints
│   └── tag.py                  # Tag CRUD endpoints
├── instance/                   # SQLite database (auto-created)
│   └── data.db
└── tests/                      # Test files
    ├── test_app.py
    └── test_user_model.py
```

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+** (3.10.3 recommended)
- **pip** (Python package manager)
- **Docker** (optional, for containerization)

### Quick Start

1. **Clone or download the project**
   ```powershell
   cd c:\Users\ajaxj\OneDrive\Desktop\py
   ```

2. **Activate virtual environment**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install dependencies** (if not already installed)
   ```powershell
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```powershell
   python -m flask run
   ```

   The API will be available at `http://127.0.0.1:5000`

5. **Access Swagger UI**
   Open your browser: http://127.0.0.1:5000/swagger-ui

### First Time Setup

The `.env` file is already configured with secure keys. The database will be created automatically on first run.

**Register your first user:**
```bash
curl -X POST http://127.0.0.1:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"Admin123","email":"admin@example.com"}'
```

**Login to get tokens:**
```bash
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"Admin123"}'
```

Save the `access_token` from the response!

## 📚 API Documentation

### Complete Documentation
See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for complete API reference, authentication flow, and examples.

### Quick Reference

**Swagger UI**: http://127.0.0.1:5000/swagger-ui  
**Health Check**: http://127.0.0.1:5000/health

### 🔓 Public Endpoints (No Auth)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Register new user |
| POST | `/login` | Login and get JWT tokens |
| GET | `/store` | List all stores |
| GET | `/item` | List all items |
| GET | `/tag/<id>` | Get tag details |

### 🔒 Protected Endpoints (JWT Required)

Add header: `Authorization: Bearer <access_token>`

#### User Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/refresh` | Refresh access token |
| GET | `/user` | Get current user |
| PUT | `/user` | Update current user (fresh token for password/email) |
| DELETE | `/user` | Delete account |
| GET | `/me/claims` | View JWT claims |

#### Admin Only
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/users` | View all users (full details) |
| DELETE | `/user/<id>` | Delete any user |
| POST | `/admin/user/<id>/toggle-admin` | Toggle admin status |
| POST | `/admin/user/<id>/toggle-active` | Activate/deactivate user |

#### Store Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/store` | Create store |
| DELETE | `/store/<id>` | Delete store |

#### Item Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/item` | Create item |
| PUT | `/item/<id>` | Update item |
| DELETE | `/item/<id>` | Delete item |

#### Tag Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/store/<id>/tag` | Create tag |
| PUT | `/tag/<id>` | Update tag |
| DELETE | `/tag/<id>` | Delete tag |
| POST | `/item/<id>/tag/<tag_id>` | Link tag to item |
| DELETE | `/item/<id>/tag/<tag_id>` | Unlink tag |

## Docker Deployment

### Build and run with Docker

```powershell
# Build the image
docker build -t flask-smorest-api .

# Run the container
docker run -dp 5000:5000 flask-smorest-api
```

### Using Docker Compose

```powershell
# Start the application
docker compose up --build

# Stop the application
docker compose down
```

## 🧪 Testing

### Run Tests
```powershell
pytest                          # Run all tests
pytest -v                       # Verbose output
pytest --cov=. --cov-report=html   # With coverage report
```

### Sample Data
```powershell
python insert_sample_data.py    # Add stores and items
python insert_sample_tags.py    # Add tags
python link_items_tags.py       # Link items to tags
```

## 🔐 Authentication Flow

1. **Register** → Get user account
2. **Login** → Get `access_token` (1 hour) and `refresh_token` (30 days)
3. **Use Token** → Add `Authorization: Bearer <access_token>` to requests
4. **Refresh** → Use `refresh_token` to get new `access_token` when expired

### Admin Features

**Create Admin User:**
```powershell
python create_admin.py
# Default credentials: admin/Admin123

# Or custom credentials
python create_admin.py myadmin MyPassword123

# Or create test users
python create_admin.py --test-users
```

**Admin Capabilities:**
- View all users with full details
- Delete any user account
- Toggle admin status for users
- Activate/deactivate user accounts
- Access all admin-only endpoints

### Using Tokens in Swagger UI

1. Click **POST /login** and enter credentials
2. Copy the `access_token` from response
3. Click **🔓 Authorize** button (top right)
4. Paste token (without "Bearer" prefix)
5. Click **Authorize** then **Close**
6. All protected endpoints now work!

## 🗄️ Database Schema

### Relationships
- **Store** → Items (One-to-Many)
- **Store** → Tags (One-to-Many)
- **Items** ↔ Tags (Many-to-Many via `item_tags` table)

### Models
- **User**: Authentication and profile
- **Store**: Store information
- **Item**: Product items with price
- **Tag**: Categorization tags
- **item_tags**: Association table for Items-Tags relationship

## ⚙️ Configuration

Edit `.env` file to customize:

```env
# Flask
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here

# Environment
FLASK_ENV=development          # or production
FLASK_DEBUG=1                  # 0 for production

# JWT Token Expiration
JWT_ACCESS_TOKEN_EXPIRES=3600   # 1 hour
JWT_REFRESH_TOKEN_EXPIRES=2592000  # 30 days

# Database
DATABASE_URL=sqlite:///data.db

# API
API_TITLE=Stores REST API
API_VERSION=v1
```

### Generate New Secrets
```powershell
python generate_secret_key.py
# Copy the generated keys to .env file
```

## 🚢 Docker Deployment

### Build and Run
```powershell
docker build -t flask-api .
docker run -dp 5000:5000 flask-api
```

### Using Docker Compose
```powershell
docker compose up --build
docker compose down
```

## 📝 Validation Rules

### User Registration
- **username**: 1-50 characters, unique (case-insensitive)
- **password**: Minimum 6 characters
- **email**: Valid email format, unique (optional)
- **first_name/last_name**: Optional, max 50 characters

### Items
- **name**: 1-100 characters
- **price**: Minimum 0.01
- **store_id**: Must exist

### Stores & Tags
- **name**: 1-100 characters

## ⚠️ Error Handling

The API provides detailed error messages:

**401 - No Token:**
```json
{
  "message": "Authentication required. Please login to get an access token.",
  "error": "authorization_required",
  "hint": "Use POST /login with your credentials to obtain a token"
}
```

**401 - Expired Token:**
```json
{
  "message": "The token has expired. Please refresh your token or login again.",
  "error": "token_expired",
  "hint": "Use POST /refresh with your refresh_token to get a new access_token"
}
```

All errors include helpful hints for resolution!

## 🔒 Security Features

- ✅ **Password Hashing** - PBKDF2-SHA256
- ✅ **JWT Tokens** - Secure authentication
- ✅ **Case-insensitive lookups** - Prevents duplicate usernames
- ✅ **Input validation** - Marshmallow schemas
- ✅ **SQL Injection protection** - SQLAlchemy ORM
- ✅ **Error handlers** - No sensitive data leakage
- ✅ **Environment secrets** - `.env` not in version control

## 🎯 Future Enhancements

- [ ] Token blocklist for logout
- [ ] Rate limiting
- [ ] Email verification
- [ ] Password reset functionality
- [ ] Admin panel
- [ ] Pagination for list endpoints
- [ ] File upload for item images
- [ ] Search and filtering
- [ ] PostgreSQL for production
- [ ] Redis caching
- [ ] CI/CD pipeline

## 📖 Additional Documentation

- **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - Complete API reference
- **[JWT_CLAIMS_AND_AUTHORIZATION.md](JWT_CLAIMS_AND_AUTHORIZATION.md)** - JWT claims & authorization guide
- **[JWT_IMPLEMENTATION_SUMMARY.md](JWT_IMPLEMENTATION_SUMMARY.md)** - Authorization features summary
- **[JWT_SETUP.md](JWT_SETUP.md)** - JWT configuration details
- **[TAGS_IMPLEMENTATION.md](TAGS_IMPLEMENTATION.md)** - Many-to-many relationships
- **[MODELS_USAGE.md](MODELS_USAGE.md)** - SQLAlchemy models guide

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License.

## 👤 Author

Built with ❤️ using Flask and Python

---

**Quick Commands:**
```powershell
# Start app
.\.venv\Scripts\Activate.ps1; python -m flask run

# Generate secrets
python generate_secret_key.py

# Run tests
pytest -v

# View API docs
start http://127.0.0.1:5000/swagger-ui
```
