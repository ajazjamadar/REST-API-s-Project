# Many-to-Many Relationship: Items ↔ Tags

## ✅ Implementation Complete!

Your **Items ↔ Tags many-to-many relationship** is now fully implemented and working!

## Database Schema

```
items (many)                item_tags (junction)           tags (many)
├── id (PK)                 ├── item_id (FK → items.id)   ├── id (PK)
├── name                    └── tag_id (FK → tags.id)     ├── name (unique)
├── price                                                  ├── store_id (FK)
├── store_id (FK)                                          └── store (relationship)
└── tags (relationship) ←──────────────────────────────→ └── items (relationship)
```

### Relationship Details
- **Many items** can have **many tags**
- **Many tags** can be associated with **many items**
- **Junction table**: `item_tags` connects items and tags
- **Store constraint**: Items and tags must belong to the same store to be linked

## Database Relationships Summary

### 1. Store → Items (One-to-Many) ✅
- One store has many items
- Each item belongs to one store
- Cascade delete: Deleting store deletes its items

### 2. Store → Tags (One-to-Many) ✅
- One store has many tags
- Each tag belongs to one store
- Cascade delete: Deleting store deletes its tags

### 3. Items ↔ Tags (Many-to-Many) ✅
- Many items can have many tags
- Many tags can be on many items
- Junction table: `item_tags`

## Files Modified

### ✅ Models
- **`models/item_tags.py`** - Association table (junction table)
- **`models/item.py`** - Added `tags` relationship
- **`models/tag.py`** - Added `items` relationship
- **`models/__init__.py`** - Exports `item_tags`

### ✅ Resources (API Endpoints)
- **`resources/tag.py`** - Added link/unlink endpoints:
  - `POST /item/<item_id>/tag/<tag_id>` - Link tag to item
  - `DELETE /item/<item_id>/tag/<tag_id>` - Unlink tag from item
  - `GET /item/<item_id>/tag` - Get all tags for an item

### ✅ Schemas (Validation)
- **`schemas.py`** - Updated:
  - `ItemSchema` - Added `tags` field (list of nested tags)
  - `TagsSchema` - Added `items` field (list of nested items)

### ✅ Test Scripts
- **`link_items_tags.py`** - Demonstrates many-to-many relationships

## API Endpoints

### Link a Tag to an Item
```http
POST /item/<item_id>/tag/<tag_id>
```
**Response:** Tag details with 201 status
**Validation:** Item and tag must belong to same store

### Unlink a Tag from an Item
```http
DELETE /item/<item_id>/tag/<tag_id>
```
**Response:** 204 No Content

### Get All Tags for an Item
```http
GET /item/<item_id>/tag
```
**Response:** List of tags associated with the item

### Get All Items for a Tag
```http
GET /tag/<tag_id>
```
**Response:** Tag details including associated items

## Test Results

After running `link_items_tags.py`:

### Items and Their Tags:
- **Laptop ($999.99)**: Premium, New Arrival
- **Mouse ($29.99)**: Sale
- **Keyboard ($79.99)**: Sale, New Arrival

### Tags and Their Items:
- **Premium**: Laptop
- **Sale**: Mouse, Keyboard
- **New Arrival**: Laptop, Keyboard

## Code Examples

### Link a Tag to an Item
```python
item = ItemModel.query.get(1)  # Laptop
tag = TagModel.query.get(1)    # Premium

# Add tag to item
item.tags.append(tag)
db.session.commit()
```

### Unlink a Tag from an Item
```python
item = ItemModel.query.get(1)  # Laptop
tag = TagModel.query.get(1)    # Premium

# Remove tag from item
item.tags.remove(tag)
db.session.commit()
```

### Get All Tags for an Item
```python
item = ItemModel.query.get(1)  # Laptop
tags = item.tags.all()         # Returns list of TagModel objects

for tag in tags:
    print(tag.name)  # Premium, New Arrival
```

### Get All Items with a Specific Tag
```python
tag = TagModel.query.filter_by(name="Sale").first()
items = tag.items.all()  # Returns list of ItemModel objects

for item in items:
    print(f"{item.name}: ${item.price}")  # Mouse: $29.99, Keyboard: $79.99
```

### Count Tags per Item
```python
item = ItemModel.query.get(1)
tag_count = item.tags.count()  # Returns integer
```

### Count Items per Tag
```python
tag = TagModel.query.get(2)
item_count = tag.items.count()  # Returns integer
```

## Complete Database Structure

```
┌─────────────────┐
│     stores      │
│  id, name       │
└────────┬────────┘
         │
         ├─────────────────────────────┐
         │                             │
         ↓                             ↓
┌─────────────────┐            ┌─────────────────┐
│     items       │            │      tags       │
│ id, name, price │            │   id, name      │
│   store_id      │            │   store_id      │
└────────┬────────┘            └────────┬────────┘
         │                              │
         │      ┌───────────────┐       │
         └─────→│  item_tags    │←──────┘
                │ item_id       │
                │ tag_id        │
                └───────────────┘
```

## Complete Relationship Summary

Your API now has **three types of relationships**:

1. **Store → Items** (One-to-Many) ✅
2. **Store → Tags** (One-to-Many) ✅
3. **Items ↔ Tags** (Many-to-Many) ✅

All relationships are **production-ready**! 🚀
