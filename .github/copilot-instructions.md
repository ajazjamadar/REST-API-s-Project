# Copilot Instructions - Flask REST API Project

## Project Overview
This is a Flask-based REST API for managing stores and items using Flask-Smorest, Marshmallow for validation, and an in-memory database.

## Architecture & Patterns

### Application Factory Pattern
- Use `create_app()` in `app.py` - supports different configurations (dev/prod/test)
- Configuration managed via `config.py` with environment-based classes
- Environment variables loaded from `.env` (see `.env.example`)

### Blueprint Structure
- **Modular design**: Each resource has its own blueprint in `resources/`
- `resources/item.py` - Item CRUD operations
- `resources/store.py` - Store CRUD operations
- Each blueprint uses `MethodView` classes for organizing HTTP methods

### Data Validation Pattern
All endpoints use Marshmallow schemas (`schemas.py`):
- `@blp.arguments(Schema)` - validates incoming request data
- `@blp.response(status, Schema)` - validates and serializes responses
- Schemas include validators: `validate.Length()`, `validate.Range()`

Example from `resources/item.py`:
```python
@blp.arguments(ItemSchema)
@blp.response(201, ItemSchema)
def post(self, item_data):
    # item_data is already validated
```

### Database
- Currently using in-memory dictionaries in `db.py`
- Format: `items = {}` and `stores = {}`
- Keys are UUID hex strings, values are dictionaries with item/store data

## Development Workflows

### Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
```

### Running Locally
```powershell
flask run  # Runs on http://127.0.0.1:5000
# Visit /swagger-ui for interactive API docs
# Visit /health for health check
```

### Docker
```powershell
docker build -t flask-smorest-api .
docker run -dp 5000:5000 flask-smorest-api
# Or use: docker compose up --build
```

### Testing
```powershell
pytest                          # Run all tests
pytest --cov=. --cov-report=html  # With coverage
```

## Key Conventions

### Validation Rules
- **Item names/Store names**: 1-100 characters (enforced by Marshmallow)
- **Item prices**: Minimum 0.01 (enforced by `validate.Range(min=0.01)`)
- **IDs**: Auto-generated using `uuid.uuid4().hex`

### Error Handling
- Use `abort(status_code, message="...")` from flask_smorest
- Global handlers in `app.py` for 404 and 500 errors
- Marshmallow automatically returns 422 for validation errors

### HTTP Status Codes
- 200: Successful GET/PUT
- 201: Successful POST (resource created)
- 204: Successful DELETE (no content)
- 400: Bad request (duplicate item)
- 404: Resource not found
- 422: Validation error (Marshmallow)

## When Adding New Features

### New Resource Endpoint
1. Create schema in `schemas.py`
2. Create blueprint file in `resources/`
3. Use `MethodView` classes for each route
4. Decorate with `@blp.arguments()` and `@blp.response()`
5. Register blueprint in `app.py` via `api.register_blueprint()`
6. Write tests in `test_app.py`

### Example Resource Structure
```python
@blp.route("/resource")
class ResourceList(MethodView):
    @blp.response(200, ResourceSchema(many=True))
    def get(self): ...
    
    @blp.arguments(ResourceSchema)
    @blp.response(201, ResourceSchema)
    def post(self, data): ...
```

## Integration Points

- **Flask-Smorest**: Automatic OpenAPI/Swagger generation
- **Marshmallow**: Schema-based validation on all I/O
- **python-dotenv**: Environment variable management via `.env`
- **Docker**: Containerized deployment using `Dockerfile`

## Testing Approach
- Tests use `app.test_client()` for endpoint testing
- Fixtures in `test_app.py` clear db between tests
- Test file organization: classes per resource, methods per operation

## Files Not to Edit Directly
- `__pycache__/` - auto-generated
- `.venv/` - virtual environment
- `.env` - contains secrets (use `.env.example` as template)

## Quick Reference Commands
```powershell
# Development
flask run
.\.venv\Scripts\Activate.ps1

# Testing
pytest -v

# Docker
docker compose up --build
docker compose down

# Code quality
black .
flake8 .
```
