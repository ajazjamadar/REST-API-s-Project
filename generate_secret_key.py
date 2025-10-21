"""
Generate secure secret keys for Flask and JWT configuration

Run this script to generate random secret keys:
    python generate_secret_key.py

Add the generated keys to your .env file
"""

import secrets

def generate_secret_key(length=32):
    """Generate a cryptographically secure secret key"""
    return secrets.token_hex(length)

if __name__ == "__main__":
    print("=" * 70)
    print("🔐 Secret Key Generator")
    print("=" * 70)
    
    # Generate Flask SECRET_KEY
    flask_secret = generate_secret_key(32)
    print(f"\n📝 Flask SECRET_KEY (64 characters):")
    print(f"SECRET_KEY={flask_secret}")
    
    # Generate JWT_SECRET_KEY
    jwt_secret = generate_secret_key(32)
    print(f"\n🔑 JWT_SECRET_KEY (64 characters):")
    print(f"JWT_SECRET_KEY={jwt_secret}")
    
    print("\n" + "=" * 70)
    print("📋 Copy these to your .env file:")
    print("=" * 70)
    print(f"\nSECRET_KEY={flask_secret}")
    print(f"JWT_SECRET_KEY={jwt_secret}")
    
    print("\n" + "=" * 70)
    print("⚠️  IMPORTANT:")
    print("   - Never commit these keys to version control")
    print("   - Keep your .env file in .gitignore")
    print("   - Use different keys for development and production")
    print("   - Regenerate keys if they are ever compromised")
    print("=" * 70)
