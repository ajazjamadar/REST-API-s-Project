"""
Test script for logout and token blocklist functionality

This script demonstrates:
1. User login to get access and refresh tokens
2. Using the access token on protected endpoints
3. Logging out (revoking the access token)
4. Attempting to use the revoked token (should fail)
5. Logging out the refresh token
6. Admin viewing and clearing the blocklist
"""

import requests
import json
from pprint import pprint

BASE_URL = "http://127.0.0.1:5000"

def print_header(text):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_response(response, title="Response"):
    print(f"\n{title}:")
    print(f"Status Code: {response.status_code}")
    try:
        print("Body:")
        pprint(response.json())
    except:
        print(f"Body: {response.text}")


def test_logout_flow():
    """Test the complete logout flow"""
    
    print_header("STEP 1: Login as regular user")
    login_data = {
        "username": "testuser",
        "password": "testpassword"
    }
    
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    print_response(response, "Login Response")
    
    if response.status_code != 200:
        print("\n❌ Login failed! Make sure the test user exists.")
        print("Create one with: python insert_sample_data.py")
        return
    
    tokens = response.json()
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]
    
    print(f"\n✅ Got tokens:")
    print(f"  Access Token: {access_token[:50]}...")
    print(f"  Refresh Token: {refresh_token[:50]}...")
    
    
    print_header("STEP 2: Use access token on protected endpoint")
    headers = {"Authorization": f"Bearer {access_token}"}
    
    response = requests.get(f"{BASE_URL}/user", headers=headers)
    print_response(response, "Get User Profile Response")
    
    if response.status_code == 200:
        print("\n✅ Access token works - can access protected endpoint")
    else:
        print("\n❌ Failed to access protected endpoint")
        return
    
    
    print_header("STEP 3: Logout (revoke access token)")
    response = requests.post(f"{BASE_URL}/logout", headers=headers)
    print_response(response, "Logout Response")
    
    if response.status_code == 200:
        print("\n✅ Access token has been revoked")
    else:
        print("\n❌ Logout failed")
        return
    
    
    print_header("STEP 4: Try to use revoked access token")
    response = requests.get(f"{BASE_URL}/user", headers=headers)
    print_response(response, "Attempt to Use Revoked Token")
    
    if response.status_code == 401:
        print("\n✅ Revoked token correctly rejected!")
    else:
        print("\n❌ Revoked token was still accepted (BUG!)")
    
    
    print_header("STEP 5: Logout refresh token")
    refresh_headers = {"Authorization": f"Bearer {refresh_token}"}
    response = requests.post(f"{BASE_URL}/logout/refresh", headers=refresh_headers)
    print_response(response, "Logout Refresh Token Response")
    
    if response.status_code == 200:
        print("\n✅ Refresh token has been revoked")
    else:
        print("\n❌ Refresh token logout failed")
    
    
    print_header("STEP 6: Try to refresh with revoked refresh token")
    response = requests.post(f"{BASE_URL}/refresh", headers=refresh_headers)
    print_response(response, "Attempt to Refresh with Revoked Token")
    
    if response.status_code == 401:
        print("\n✅ Revoked refresh token correctly rejected!")
    else:
        print("\n❌ Revoked refresh token was still accepted (BUG!)")


def test_admin_blocklist_management():
    """Test admin blocklist management endpoints"""
    
    print_header("ADMIN BLOCKLIST MANAGEMENT")
    
    # Login as admin
    print("\nLogging in as admin...")
    login_data = {
        "username": "admin",
        "password": "Admin123"
    }
    
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    
    if response.status_code != 200:
        print("\n❌ Admin login failed! Make sure admin user exists.")
        print("Create one with: python create_admin.py")
        return
    
    admin_token = response.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    print("✅ Admin logged in")
    
    
    print_header("View Blocklist Size")
    response = requests.get(f"{BASE_URL}/admin/blocklist", headers=admin_headers)
    print_response(response, "Blocklist Stats")
    
    if response.status_code == 200:
        blocklist_data = response.json()
        print(f"\n✅ Current blocklist size: {blocklist_data['blocklist_size']} tokens")
    
    
    print_header("Clear Blocklist (Admin)")
    response = requests.post(f"{BASE_URL}/admin/blocklist/clear", headers=admin_headers)
    print_response(response, "Clear Blocklist Response")
    
    if response.status_code == 200:
        clear_data = response.json()
        print(f"\n✅ Blocklist cleared! Removed {clear_data['tokens_removed']} tokens")
    
    
    print_header("Verify Blocklist is Empty")
    response = requests.get(f"{BASE_URL}/admin/blocklist", headers=admin_headers)
    if response.status_code == 200:
        blocklist_data = response.json()
        if blocklist_data['blocklist_size'] == 0:
            print(f"\n✅ Blocklist is now empty: {blocklist_data['blocklist_size']} tokens")
        else:
            print(f"\n⚠️ Blocklist still has {blocklist_data['blocklist_size']} tokens")


def main():
    print("\n" + "=" * 60)
    print("  JWT LOGOUT & BLOCKLIST TEST SUITE")
    print("=" * 60)
    print("\nMake sure Flask app is running: flask run")
    print("Make sure test users exist: python insert_sample_data.py")
    print("Make sure admin exists: python create_admin.py")
    
    try:
        # Test health endpoint to ensure server is running
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        if response.status_code != 200:
            print("\n❌ Server is not responding correctly")
            return
    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to Flask server!")
        print("Please start the server with: flask run")
        return
    except requests.exceptions.Timeout:
        print("\n❌ Server connection timeout")
        return
    
    print("\n✅ Server is running\n")
    
    # Run tests
    test_logout_flow()
    print("\n" + "-" * 60)
    test_admin_blocklist_management()
    
    print("\n" + "=" * 60)
    print("  TEST SUITE COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
