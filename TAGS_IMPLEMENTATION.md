# Tags Feature - One-to-Many Relationship

## ✅ Implementation Summary

Your **Store → Tags** one-to-many relationship is now **fully implemented and working**!

## Database Schema

```
stores (one)                    tags (many)
├── id (PK)                     ├── id (PK)
├── name (unique)               ├── name (unique)
└── items (relationship)        ├── store_id (FK → stores.id)
                                └── store (relationship)
```

### Relationship Details
- **One store** can have **many tags**
- **Each tag** belongs to **one store**
- **Cascade delete**: When a store is deleted, all its tags are deleted
- **Foreign key**: `tags.store_id` references `stores.id`

## Files Created/Modified

### ✅ Models
- **`models/tag.py`** - TagModel with store relationship
- **`models/store.py`** - Added tags relationship with cascade delete
- **`models/__init__.py`** - Exports TagModel

### ✅ Resources (API Endpoints)
- **`resources/tag.py`** - Complete CRUD operations for tags

### ✅ Schemas (Validation)
- **`schemas.py`** - TagsSchema with validation (1-50 characters)

### ✅ Application
- **`app.py`** - Registered TagBlueprint

### ✅ Sample Data
- **`insert_sample_tags.py`** - Sample tags for testing

## API Endpoints

### Get All Tags for a Store
```http
GET /store/<store_id>/tag
```
**Response:** List of all tags belonging to the store

### Create a Tag for a Store
```http
POST /store/<store_id>/tag
Content-Type: application/json

{
  "name": "Premium"
}
```
**Response:** Created tag with 201 status

### Get a Specific Tag
```http
GET /tag/<tag_id>
```
**Response:** Tag details

### Update a Tag
```http
PUT /tag/<tag_id>
Content-Type: application/json

{
  "name": "Super Premium"
}
```
**Response:** Updated tag

### Delete a Tag
```http
DELETE /tag/<tag_id>
```
**Response:** 204 No Content

## Features Implemented

### ✅ Database Features
- [x] TagModel with proper foreign key
- [x] One-to-many relationship (Store → Tags)
- [x] Cascade delete (deleting store deletes its tags)
- [x] Unique constraint on tag names
- [x] `__repr__()` method for debugging

### ✅ Validation Features
- [x] Tag name: 1-50 characters (Marshmallow validation)
- [x] Store existence validation before creating tag
- [x] IntegrityError handling for duplicate tag names
- [x] 404 errors with `get_or_404()` for non-existent resources

### ✅ API Features
- [x] Complete CRUD operations (Create, Read, Update, Delete)
- [x] Flask-Smorest decorators (`@blp.arguments`, `@blp.response`)
- [x] Automatic OpenAPI/Swagger documentation
- [x] Proper HTTP status codes (200, 201, 204, 400, 404, 500)
- [x] Error handling with meaningful messages

### ✅ Security Features
- [x] Prevents changing store_id during tag update
- [x] Validates store exists before creating tag
- [x] Rollback on SQLAlchemy errors
- [x] Unique constraint prevents duplicate tag names

## Sample Data Results

After running `insert_sample_tags.py`:

**Electronics Store** (3 tags):
- Premium
- Sale
- New Arrival

**Clothing Store** (2 tags):
- Summer Collection
- Clearance

**Book Store** (3 tags):
- Bestseller
- Fiction
- Non-Fiction

**Total: 8 tags across 3 stores**

## Code Examples

### Query All Tags for a Store
```python
store = StoreModel.query.get(1)
tags = store.tags.all()  # Returns list of TagModel objects
```

### Get Tag's Store
```python
tag = TagModel.query.get(1)
store_name = tag.store.name  # Access store through relationship
```

### Count Tags per Store
```python
store = StoreModel.query.get(1)
tag_count = store.tags.count()  # Returns integer
```

### Create Tag Programmatically
```python
new_tag = TagModel(name="Limited Edition", store_id=1)
db.session.add(new_tag)
db.session.commit()
```

## Testing

Run the Flask app:
```powershell
flask run
```

Visit Swagger UI:
```
http://127.0.0.1:5000/swagger-ui
```

Test the tag endpoints in the interactive documentation!

## What's Working Perfectly

✅ **Database relationship** - One-to-many properly configured  
✅ **Cascade deletes** - Tags deleted when store is deleted  
✅ **Foreign key validation** - Can't create tag for non-existent store  
✅ **Unique constraints** - Can't create duplicate tag names  
✅ **Complete CRUD** - All operations work correctly  
✅ **Error handling** - Proper 404, 400, and 500 responses  
✅ **Sample data** - Successfully inserted 8 tags  
✅ **Swagger docs** - Automatically generated API documentation  

## No Issues Found! 🎉

Your tags implementation is **production-ready**. The one-to-many relationship between stores and tags is correctly implemented with:
- Proper foreign keys
- Cascade deletes
- Validation
- Error handling
- Complete CRUD operations
- Swagger documentation

Great job! 🚀
