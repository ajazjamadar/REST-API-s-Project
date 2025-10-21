"""
Script to demonstrate many-to-many relationship between items and tags
This script links tags to items and shows the relationship
"""

from app import create_app
from db import db
from models import StoreModel, ItemModel, TagModel

app = create_app()

with app.app_context():
    # Get stores
    electronics_store = StoreModel.query.filter_by(name="Electronics Store").first()
    clothing_store = StoreModel.query.filter_by(name="Clothing Store").first()
    book_store = StoreModel.query.filter_by(name="Book Store").first()
    
    if not electronics_store or not clothing_store or not book_store:
        print("⚠️  Please run insert_sample_data.py first!")
        exit(1)
    
    # Get tags
    premium_tag = TagModel.query.filter_by(name="Premium").first()
    sale_tag = TagModel.query.filter_by(name="Sale").first()
    new_arrival_tag = TagModel.query.filter_by(name="New Arrival").first()
    
    if not premium_tag or not sale_tag or not new_arrival_tag:
        print("⚠️  Please run insert_sample_tags.py first!")
        exit(1)
    
    # Get items
    laptop = ItemModel.query.filter_by(name="Laptop").first()
    mouse = ItemModel.query.filter_by(name="Mouse").first()
    keyboard = ItemModel.query.filter_by(name="Keyboard").first()
    
    if not laptop or not mouse or not keyboard:
        print("⚠️  Items not found!")
        exit(1)
    
    print("🔗 Linking tags to items...")
    print("=" * 60)
    
    try:
        # Link Premium and New Arrival tags to Laptop
        if premium_tag not in laptop.tags.all():
            laptop.tags.append(premium_tag)
            print(f"✓ Linked 'Premium' tag to Laptop")
        
        if new_arrival_tag not in laptop.tags.all():
            laptop.tags.append(new_arrival_tag)
            print(f"✓ Linked 'New Arrival' tag to Laptop")
        
        # Link Sale tag to Mouse
        if sale_tag not in mouse.tags.all():
            mouse.tags.append(sale_tag)
            print(f"✓ Linked 'Sale' tag to Mouse")
        
        # Link Sale and New Arrival tags to Keyboard
        if sale_tag not in keyboard.tags.all():
            keyboard.tags.append(sale_tag)
            print(f"✓ Linked 'Sale' tag to Keyboard")
        
        if new_arrival_tag not in keyboard.tags.all():
            keyboard.tags.append(new_arrival_tag)
            print(f"✓ Linked 'New Arrival' tag to Keyboard")
        
        db.session.commit()
        print("\n✅ All tags linked successfully!")
        
    except Exception as e:
        db.session.rollback()
        print(f"\n❌ Error linking tags: {e}")
        exit(1)
    
    # Display many-to-many relationships
    print("\n" + "=" * 60)
    print("📊 Many-to-Many Relationships")
    print("=" * 60)
    
    print("\n🏷️  Items and their Tags:")
    print("-" * 60)
    for item in ItemModel.query.filter_by(store_id=electronics_store.id).all():
        tags = item.tags.all()
        if tags:
            tag_names = [tag.name for tag in tags]
            print(f"\n{item.name} (${item.price}):")
            print(f"  Tags: {', '.join(tag_names)}")
        else:
            print(f"\n{item.name} (${item.price}):")
            print(f"  Tags: None")
    
    print("\n\n🏷️  Tags and their Items:")
    print("-" * 60)
    for tag in TagModel.query.filter_by(store_id=electronics_store.id).all():
        items = tag.items.all()
        if items:
            item_names = [f"{item.name} (${item.price})" for item in items]
            print(f"\n{tag.name}:")
            print(f"  Items: {', '.join(item_names)}")
        else:
            print(f"\n{tag.name}:")
            print(f"  Items: None")
    
    # Query examples
    print("\n\n" + "=" * 60)
    print("📝 Query Examples")
    print("=" * 60)
    
    # 1. Find all items with "Sale" tag
    sale_items = sale_tag.items.all()
    print(f"\n1. Items with 'Sale' tag:")
    for item in sale_items:
        print(f"   - {item.name} (${item.price})")
    
    # 2. Find all tags for Laptop
    laptop_tags = laptop.tags.all()
    print(f"\n2. Tags for Laptop:")
    for tag in laptop_tags:
        print(f"   - {tag.name}")
    
    # 3. Count items per tag
    print(f"\n3. Item count per tag:")
    for tag in TagModel.query.filter_by(store_id=electronics_store.id).all():
        print(f"   {tag.name}: {tag.items.count()} items")
    
    # 4. Count tags per item
    print(f"\n4. Tag count per item:")
    for item in ItemModel.query.filter_by(store_id=electronics_store.id).all():
        print(f"   {item.name}: {item.tags.count()} tags")
    
    print("\n" + "=" * 60)
    print("✅ Many-to-Many relationship demonstration complete!")
    print("=" * 60)
