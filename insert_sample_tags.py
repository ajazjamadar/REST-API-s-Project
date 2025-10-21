"""
Script to insert sample tags data and demonstrate tags functionality
"""

from app import create_app
from db import db
from models import StoreModel, TagModel

app = create_app()

with app.app_context():
    # Get existing stores
    electronics_store = StoreModel.query.filter_by(name="Electronics Store").first()
    clothing_store = StoreModel.query.filter_by(name="Clothing Store").first()
    book_store = StoreModel.query.filter_by(name="Book Store").first()
    
    if not electronics_store or not clothing_store or not book_store:
        print("⚠️  Please run insert_sample_data.py first to create stores!")
        exit(1)
    
    # Create tags for Electronics store
    electronics_tags = [
        TagModel(name="Premium", store_id=electronics_store.id),
        TagModel(name="Sale", store_id=electronics_store.id),
        TagModel(name="New Arrival", store_id=electronics_store.id),
    ]
    
    # Create tags for Clothing store
    clothing_tags = [
        TagModel(name="Summer Collection", store_id=clothing_store.id),
        TagModel(name="Clearance", store_id=clothing_store.id),
    ]
    
    # Create tags for Book Store
    book_tags = [
        TagModel(name="Bestseller", store_id=book_store.id),
        TagModel(name="Fiction", store_id=book_store.id),
        TagModel(name="Non-Fiction", store_id=book_store.id),
    ]
    
    # Add all tags
    all_tags = electronics_tags + clothing_tags + book_tags
    
    try:
        for tag in all_tags:
            db.session.add(tag)
        db.session.commit()
        print("✅ Sample tags inserted successfully!")
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error inserting tags: {e}")
        exit(1)
    
    # Display summary
    print(f"\n📊 Database Summary:")
    print(f"Total stores: {StoreModel.query.count()}")
    print(f"Total tags: {TagModel.query.count()}")
    
    # Display tags by store
    print(f"\n🏪 Tags by Store:")
    for store in StoreModel.query.all():
        tags = store.tags.all()
        print(f"\n{store.name}:")
        for tag in tags:
            print(f"  - {tag.name} (ID: {tag.id})")
    
    # Query examples
    print(f"\n📝 Query Examples:")
    
    # Get all tags for Electronics store
    electronics_tags = electronics_store.tags.all()
    print(f"\n1. Tags in Electronics store: {[tag.name for tag in electronics_tags]}")
    
    # Get a specific tag
    premium_tag = TagModel.query.filter_by(name="Premium").first()
    if premium_tag:
        print(f"\n2. Premium tag belongs to: {premium_tag.store.name}")
    
    # Count tags per store
    print(f"\n3. Tag counts per store:")
    for store in StoreModel.query.all():
        print(f"   {store.name}: {store.tags.count()} tags")
