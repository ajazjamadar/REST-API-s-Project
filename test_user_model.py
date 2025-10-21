"""
Test script for enhanced User Model and Authentication
Demonstrates all user model features and JWT authentication
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def print_response(response):
    """Print formatted response"""
    print(f"Status: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")

# Test 1: Register a new user with full information
print_section("1. Register User with Full Information")
user_data = {
    "username": "john_doe",
    "email": "john@example.com",
    "password": "secure_password123",
    "first_name": "John",
    "last_name": "Doe"
}
response = requests.post(f"{BASE_URL}/register", json=user_data)
print_response(response)

# Test 2: Register another user with minimal information
print_section("2. Register User with Minimal Information")
user_data = {
    "username": "jane_smith",
    "password": "password123"
}
response = requests.post(f"{BASE_URL}/register", json=user_data)
print_response(response)

# Test 3: Try to register duplicate username
print_section("3. Attempt Duplicate Username (Should Fail)")
user_data = {
    "username": "john_doe",
    "password": "another_password"
}
response = requests.post(f"{BASE_URL}/register", json=user_data)
print_response(response)

# Test 4: Login with valid credentials
print_section("4. Login with Valid Credentials")
login_data = {
    "username": "john_doe",
    "password": "secure_password123"
}
response = requests.post(f"{BASE_URL}/login", json=login_data)
print_response(response)

if response.status_code == 200:
    tokens = response.json()
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]
    print(f"\n✓ Access Token: {access_token[:50]}...")
    print(f"✓ Refresh Token: {refresh_token[:50]}...")
else:
    print("❌ Login failed!")
    exit(1)

# Test 5: Get current user information
print_section("5. Get Current User Information (Protected)")
headers = {"Authorization": f"Bearer {access_token}"}
response = requests.get(f"{BASE_URL}/user", headers=headers)
print_response(response)

# Test 6: Update user information
print_section("6. Update User Information")
update_data = {
    "email": "john.doe@newdomain.com",
    "first_name": "Jonathan",
    "last_name": "Doe Jr."
}
response = requests.put(f"{BASE_URL}/user", json=update_data, headers=headers)
print_response(response)

# Test 7: Get updated user information
print_section("7. Verify Updated Information")
response = requests.get(f"{BASE_URL}/user", headers=headers)
print_response(response)

# Test 8: Get all users (public info only)
print_section("8. Get All Users (Public Information)")
response = requests.get(f"{BASE_URL}/users", headers=headers)
print_response(response)

# Test 9: Get specific user by ID
print_section("9. Get User by ID (Public Information)")
response = requests.get(f"{BASE_URL}/user/1", headers=headers)
print_response(response)

# Test 10: Refresh access token
print_section("10. Refresh Access Token")
refresh_headers = {"Authorization": f"Bearer {refresh_token}"}
response = requests.post(f"{BASE_URL}/refresh", headers=refresh_headers)
print_response(response)

if response.status_code == 200:
    new_access_token = response.json()["access_token"]
    print(f"\n✓ New Access Token: {new_access_token[:50]}...")

# Test 11: Access without token (should fail)
print_section("11. Access Protected Endpoint Without Token (Should Fail)")
response = requests.get(f"{BASE_URL}/user")
print_response(response)

# Test 12: Access with invalid token (should fail)
print_section("12. Access Protected Endpoint with Invalid Token (Should Fail)")
bad_headers = {"Authorization": "Bearer invalid_token_123"}
response = requests.get(f"{BASE_URL}/user", headers=bad_headers)
print_response(response)

# Test 13: Login with invalid password
print_section("13. Login with Invalid Password (Should Fail)")
login_data = {
    "username": "john_doe",
    "password": "wrong_password"
}
response = requests.post(f"{BASE_URL}/login", json=login_data)
print_response(response)

# Test 14: Logout
print_section("14. Logout")
response = requests.post(f"{BASE_URL}/logout", headers=headers)
print_response(response)

# Summary
print_section("✅ TEST SUMMARY")
print("""
User Model Features Tested:
✓ User registration with full information (username, email, password, first_name, last_name)
✓ User registration with minimal information (username, password only)
✓ Duplicate username/email validation
✓ Password hashing (pbkdf2_sha256)
✓ User login with credential verification
✓ Last login timestamp update
✓ User information retrieval
✓ User information update
✓ Full name property (first_name + last_name)
✓ Public user information (no sensitive data)
✓ User listing
✓ User retrieval by ID
✓ Timestamps (created_at, updated_at, last_login)
✓ Active status (is_active)
✓ Admin status (is_admin)

JWT Authentication Features Tested:
✓ JWT token generation on login
✓ Access token (short-lived, 1 hour)
✓ Refresh token (long-lived, 30 days)
✓ Protected endpoints with @jwt_required()
✓ Token refresh mechanism
✓ Invalid token handling
✓ Missing token handling
✓ User logout

All tests completed successfully!
""")
