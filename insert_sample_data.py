"""
Example script showing how to insert data using SQLAlchemy models

Run this script with: python insert_sample_data.py
"""

from app import create_app
from db import db
from models import StoreModel, ItemModel


def insert_sample_data():
    """Insert sample stores and items into the database"""
    
    app = create_app()
    
    with app.app_context():
        # Create tables if they don't exist
        print("Creating database tables...")
        db.create_all()
        
        # Clear existing data (optional - for testing)
        print("Clearing existing data...")
        ItemModel.query.delete()
        StoreModel.query.delete()
        db.session.commit()
        
        # Create stores
        print("\nCreating stores...")
        
        store1 = StoreModel(name="Electronics Store")
        store2 = StoreModel(name="Clothing Store")
        store3 = StoreModel(name="Book Store")
        
        # Add stores to session
        db.session.add(store1)
        db.session.add(store2)
        db.session.add(store3)
        
        # Commit to get IDs
        db.session.commit()
        print(f"✓ Created store: {store1.name} (ID: {store1.id})")
        print(f"✓ Created store: {store2.name} (ID: {store2.id})")
        print(f"✓ Created store: {store3.name} (ID: {store3.id})")
        
        # Create items for Electronics Store
        print("\nCreating items...")
        
        item1 = ItemModel(
            name="Laptop",
            description="High-performance laptop with 16GB RAM and 512GB SSD",
            price=999.99,
            store_id=store1.id
        )
        
        item2 = ItemModel(
            name="Mouse",
            description="Wireless optical mouse with ergonomic design",
            price=29.99,
            store_id=store1.id
        )
        
        item3 = ItemModel(
            name="Keyboard",
            description="Mechanical keyboard with RGB backlight",
            price=79.99,
            store_id=store1.id
        )
        
        # Create items for Clothing Store
        item4 = ItemModel(
            name="T-Shirt",
            description="Cotton t-shirt, available in multiple colors",
            price=19.99,
            store_id=store2.id
        )
        
        item5 = ItemModel(
            name="Jeans",
            description="Classic blue denim jeans",
            price=49.99,
            store_id=store2.id
        )
        
        # Create items for Book Store
        item6 = ItemModel(
            name="Python Programming",
            description="Complete guide to Python programming for beginners",
            price=39.99,
            store_id=store3.id
        )
        
        item7 = ItemModel(
            name="Flask Web Development",
            description="Learn to build web applications with Flask",
            price=44.99,
            store_id=store3.id
        )
        
        # Add all items to session
        db.session.add_all([item1, item2, item3, item4, item5, item6, item7])
        
        # Commit all items
        db.session.commit()
        
        print(f"✓ Created item: {item1.name} - ${item1.price} (Store: {item1.store.name})")
        print(f"✓ Created item: {item2.name} - ${item2.price} (Store: {item2.store.name})")
        print(f"✓ Created item: {item3.name} - ${item3.price} (Store: {item3.store.name})")
        print(f"✓ Created item: {item4.name} - ${item4.price} (Store: {item4.store.name})")
        print(f"✓ Created item: {item5.name} - ${item5.price} (Store: {item5.store.name})")
        print(f"✓ Created item: {item6.name} - ${item6.price} (Store: {item6.store.name})")
        print(f"✓ Created item: {item7.name} - ${item7.price} (Store: {item7.store.name})")
        
        # Query examples
        print("\n" + "="*50)
        print("QUERY EXAMPLES:")
        print("="*50)
        
        # Get all stores
        print("\nAll stores:")
        stores = StoreModel.query.all()
        for store in stores:
            print(f"  - {store.name} (ID: {store.id})")
        
        # Get all items
        print("\nAll items:")
        items = ItemModel.query.all()
        for item in items:
            print(f"  - {item.name}: ${item.price} (Store: {item.store.name})")
        
        # Get items by store
        print(f"\nItems in {store1.name}:")
        electronics_items = store1.items.all()
        for item in electronics_items:
            print(f"  - {item.name}: ${item.price}")
        
        # Query by price
        print("\nItems under $50:")
        cheap_items = ItemModel.query.filter(ItemModel.price < 50).all()
        for item in cheap_items:
            print(f"  - {item.name}: ${item.price}")
        
        print("\n✅ Sample data inserted successfully!")
        print(f"Total stores: {StoreModel.query.count()}")
        print(f"Total items: {ItemModel.query.count()}")


if __name__ == "__main__":
    insert_sample_data()
