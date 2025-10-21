"""
Create Admin User Script
Run this script to create an admin user for testing
"""
from app import create_app
from models import UserModel
from db import db
from passlib.hash import pbkdf2_sha256


def create_admin_user(username="admin", password="Admin123", email="admin@example.com"):
    """
    Create an admin user
    
    Args:
        username: Admin username (default: admin)
        password: Admin password (default: Admin123)
        email: Admin email (default: admin@example.com)
    """
    app = create_app()
    
    with app.app_context():
        # Check if user already exists
        existing_user = UserModel.query.filter_by(username=username).first()
        if existing_user:
            print(f"❌ User '{username}' already exists!")
            print(f"   ID: {existing_user.id}")
            print(f"   Email: {existing_user.email}")
            print(f"   Is Admin: {existing_user.is_admin}")
            print(f"   Is Active: {existing_user.is_active}")
            
            # Offer to make existing user admin
            if not existing_user.is_admin:
                response = input(f"\nMake '{username}' an admin? (y/n): ")
                if response.lower() == 'y':
                    existing_user.is_admin = True
                    db.session.commit()
                    print(f"✅ '{username}' is now an admin!")
                else:
                    print("ℹ️  No changes made.")
            return existing_user
        
        # Create new admin user
        admin = UserModel(
            username=username.lower(),
            email=email.lower() if email else None,
            password=pbkdf2_sha256.hash(password),
            first_name="Admin",
            last_name="User",
            is_admin=True,
            is_active=True
        )
        
        try:
            db.session.add(admin)
            db.session.commit()
            
            print("\n" + "="*60)
            print("✅ Admin User Created Successfully!")
            print("="*60)
            print(f"Username:  {admin.username}")
            print(f"Email:     {admin.email}")
            print(f"Password:  {password}")
            print(f"Is Admin:  {admin.is_admin}")
            print(f"Is Active: {admin.is_active}")
            print(f"User ID:   {admin.id}")
            print("="*60)
            print("\n📝 Login with these credentials:")
            print(f"   POST /login")
            print(f"   {{\n     \"username\": \"{admin.username}\",\n     \"password\": \"{password}\"\n   }}")
            print("\n🔐 You can now access admin endpoints!")
            print("="*60)
            
            return admin
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error creating admin user: {str(e)}")
            return None


def create_test_users():
    """Create multiple test users including admin"""
    app = create_app()
    
    with app.app_context():
        users = [
            {
                "username": "admin",
                "password": "Admin123",
                "email": "admin@example.com",
                "first_name": "Admin",
                "last_name": "User",
                "is_admin": True
            },
            {
                "username": "testuser",
                "password": "Test123",
                "email": "test@example.com",
                "first_name": "Test",
                "last_name": "User",
                "is_admin": False
            },
            {
                "username": "moderator",
                "password": "Mod123",
                "email": "mod@example.com",
                "first_name": "Moderator",
                "last_name": "User",
                "is_admin": False
            }
        ]
        
        created_users = []
        
        print("\n" + "="*60)
        print("Creating Test Users...")
        print("="*60 + "\n")
        
        for user_data in users:
            username = user_data["username"]
            
            # Check if user exists
            existing = UserModel.query.filter_by(username=username).first()
            if existing:
                print(f"⚠️  User '{username}' already exists, skipping...")
                continue
            
            # Create user
            user = UserModel(
                username=user_data["username"].lower(),
                email=user_data["email"].lower(),
                password=pbkdf2_sha256.hash(user_data["password"]),
                first_name=user_data["first_name"],
                last_name=user_data["last_name"],
                is_admin=user_data["is_admin"],
                is_active=True
            )
            
            db.session.add(user)
            created_users.append((user_data["username"], user_data["password"], user_data["is_admin"]))
        
        try:
            db.session.commit()
            
            print("\n✅ Test users created successfully!\n")
            print("="*60)
            print("Login Credentials:")
            print("="*60)
            
            for username, password, is_admin in created_users:
                role = "Admin" if is_admin else "User"
                print(f"\n{role}:")
                print(f"  Username: {username}")
                print(f"  Password: {password}")
            
            print("\n" + "="*60)
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Error creating test users: {str(e)}")


if __name__ == "__main__":
    import sys
    
    print("\n🔐 Admin User Creation Script")
    print("="*60)
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--test-users":
            # Create multiple test users
            create_test_users()
        else:
            # Create admin with custom credentials
            username = sys.argv[1] if len(sys.argv) > 1 else "admin"
            password = sys.argv[2] if len(sys.argv) > 2 else "Admin123"
            email = sys.argv[3] if len(sys.argv) > 3 else "admin@example.com"
            
            create_admin_user(username, password, email)
    else:
        # Create default admin
        print("\nUsage:")
        print("  python create_admin.py                    # Create default admin")
        print("  python create_admin.py admin AdminPass    # Custom credentials")
        print("  python create_admin.py --test-users       # Create multiple test users")
        print("\nCreating default admin user...\n")
        
        create_admin_user()
