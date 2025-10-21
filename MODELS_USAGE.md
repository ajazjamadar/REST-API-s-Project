# SQLAlchemy Models Usage Guide

## Models Overview

### StoreModel
```python
class StoreModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    items = db.relationship("ItemModel", back_populates="store", lazy="dynamic", cascade="all, delete")
```

### ItemModel
```python
class ItemModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float(precision=2), nullable=False)
    store_id = db.Column(db.Integer, db.ForeignKey("stores.id"), nullable=False)
    store = db.relationship("StoreModel", back_populates="items")
```

## Basic CRUD Operations

### CREATE - Insert New Records

```python
from app import create_app
from db import db
from models import StoreModel, ItemModel

app = create_app()

with app.app_context():
    # Create a store
    store = StoreModel(name="My Store")
    db.session.add(store)
    db.session.commit()
    
    # Create an item
    item = ItemModel(
        name="Product",
        price=19.99,
        store_id=store.id
    )
    db.session.add(item)
    db.session.commit()
    
    # Bulk insert multiple items
    items = [
        ItemModel(name="Item 1", price=10.00, store_id=store.id),
        ItemModel(name="Item 2", price=20.00, store_id=store.id),
        ItemModel(name="Item 3", price=30.00, store_id=store.id),
    ]
    db.session.add_all(items)
    db.session.commit()
```

### READ - Query Records

```python
# Get all records
all_stores = StoreModel.query.all()
all_items = ItemModel.query.all()

# Get by ID
store = StoreModel.query.get(1)
item = ItemModel.query.get(1)

# Get by ID or return 404
store = StoreModel.query.get_or_404(1)

# Filter queries
expensive_items = ItemModel.query.filter(ItemModel.price > 50).all()
store_by_name = StoreModel.query.filter_by(name="My Store").first()

# Complex filters
items = ItemModel.query.filter(
    ItemModel.price.between(10, 50),
    ItemModel.name.like("%Chair%")
).all()

# Count records
total_stores = StoreModel.query.count()
total_items = ItemModel.query.count()

# Order results
sorted_items = ItemModel.query.order_by(ItemModel.price.desc()).all()

# Limit results
first_5_items = ItemModel.query.limit(5).all()

# Access relationships
store = StoreModel.query.get(1)
store_items = store.items.all()  # Get all items in this store

item = ItemModel.query.get(1)
item_store = item.store  # Get the store for this item
```

### UPDATE - Modify Records

```python
# Update a single field
item = ItemModel.query.get(1)
item.price = 29.99
db.session.commit()

# Update multiple fields
item = ItemModel.query.get(1)
item.name = "Updated Name"
item.price = 39.99
db.session.commit()

# Update with dictionary
item = ItemModel.query.get(1)
updates = {"name": "New Name", "price": 49.99}
for key, value in updates.items():
    setattr(item, key, value)
db.session.commit()

# Bulk update
ItemModel.query.filter(ItemModel.store_id == 1).update({"price": 19.99})
db.session.commit()
```

### DELETE - Remove Records

```python
# Delete a single record
item = ItemModel.query.get(1)
db.session.delete(item)
db.session.commit()

# Delete with cascade (deletes store and all its items)
store = StoreModel.query.get(1)
db.session.delete(store)  # All items in this store are deleted too
db.session.commit()

# Bulk delete
ItemModel.query.filter(ItemModel.price < 10).delete()
db.session.commit()
```

## Advanced Queries

### Join Queries
```python
# Get all items with their store information
from sqlalchemy.orm import joinedload

items_with_stores = ItemModel.query.options(
    joinedload(ItemModel.store)
).all()

for item in items_with_stores:
    print(f"{item.name} from {item.store.name}")
```

### Aggregate Functions
```python
from sqlalchemy import func

# Get average price
avg_price = db.session.query(func.avg(ItemModel.price)).scalar()

# Get max price
max_price = db.session.query(func.max(ItemModel.price)).scalar()

# Count items per store
items_per_store = db.session.query(
    StoreModel.name,
    func.count(ItemModel.id)
).join(ItemModel).group_by(StoreModel.id).all()
```

### Pagination
```python
# Get page 1 with 10 items per page
page = 1
per_page = 10
pagination = ItemModel.query.paginate(page=page, per_page=per_page)

items = pagination.items
total_pages = pagination.pages
has_next = pagination.has_next
has_prev = pagination.has_prev
```

## Error Handling

```python
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

try:
    store = StoreModel(name="Duplicate Name")
    db.session.add(store)
    db.session.commit()
except IntegrityError:
    db.session.rollback()
    print("Store with this name already exists!")
except SQLAlchemyError as e:
    db.session.rollback()
    print(f"Database error: {e}")
```

## Transaction Management

```python
try:
    # Start transaction (implicit)
    store = StoreModel(name="New Store")
    db.session.add(store)
    
    item = ItemModel(name="Item", price=10.00, store_id=store.id)
    db.session.add(item)
    
    # Commit transaction
    db.session.commit()
except Exception as e:
    # Rollback on error
    db.session.rollback()
    raise e
```

## Running Scripts

To run any script that uses the models:

```bash
python your_script.py
```

Make sure to:
1. Create the app context with `create_app()`
2. Use `with app.app_context():`
3. Always commit changes with `db.session.commit()`

## Example: Complete Script

```python
from app import create_app
from db import db
from models import StoreModel, ItemModel

def main():
    app = create_app()
    
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Insert data
        store = StoreModel(name="Tech Store")
        db.session.add(store)
        db.session.commit()
        
        item = ItemModel(name="Laptop", price=999.99, store_id=store.id)
        db.session.add(item)
        db.session.commit()
        
        # Query data
        all_stores = StoreModel.query.all()
        for store in all_stores:
            print(f"Store: {store.name}")
            for item in store.items:
                print(f"  - {item.name}: ${item.price}")

if __name__ == "__main__":
    main()
```
