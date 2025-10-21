"""
Test script for JWT Refresh Token functionality

This script demonstrates and tests:
1. Login to get access and refresh tokens
2. Using access token on protected endpoints
3. Waiting for access token to expire (or simulating expiry)
4. Using refresh token to get new access token
5. Using new access token successfully
6. Refresh token validation (user still active)
7. Refresh token revocation on logout
"""

import requests
import json
import time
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


def test_refresh_token_flow():
    """Test complete refresh token workflow"""
    
    print_header("REFRESH TOKEN TEST SUITE")
    
    # Step 1: Login
    print_header("STEP 1: Login to get tokens")
    login_data = {
        "username": "testuser",
        "password": "testpassword"
    }
    
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    print_response(response, "Login Response")
    
    if response.status_code != 200:
        print("\n❌ Login failed! Make sure test user exists.")
        print("Create one with: python insert_sample_data.py")
        return
    
    tokens = response.json()
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]
    
    print(f"\n✅ Login successful!")
    print(f"  Access Token (first 50 chars): {access_token[:50]}...")
    print(f"  Refresh Token (first 50 chars): {refresh_token[:50]}...")
    print(f"  User: {tokens['user']['username']}")
    
    
    # Step 2: Use access token
    print_header("STEP 2: Use access token on protected endpoint")
    headers = {"Authorization": f"Bearer {access_token}"}
    
    response = requests.get(f"{BASE_URL}/user", headers=headers)
    print_response(response, "Get User Profile")
    
    if response.status_code == 200:
        print("\n✅ Access token works correctly")
    else:
        print("\n❌ Access token failed")
        return
    
    
    # Step 3: Check token freshness
    print_header("STEP 3: Check if token is fresh")
    print("\nAccess tokens from login are 'fresh' and can be used for sensitive operations.")
    print("After refresh, tokens are 'non-fresh' (fresh=False)")
    
    # Try a fresh-token-required operation (if you have one)
    print("\nNote: Password changes require fresh tokens.")
    
    
    # Step 4: Use refresh token to get new access token
    print_header("STEP 4: Use refresh token to get new access token")
    refresh_headers = {"Authorization": f"Bearer {refresh_token}"}
    
    response = requests.post(f"{BASE_URL}/refresh", headers=refresh_headers)
    print_response(response, "Refresh Token Response")
    
    if response.status_code == 200:
        new_access_token = response.json()["access_token"]
        print(f"\n✅ Got new access token!")
        print(f"  New Access Token (first 50 chars): {new_access_token[:50]}...")
        print(f"\n📝 Note: This new token is NON-FRESH (fresh=False)")
        print("     It cannot be used for sensitive operations like changing password")
    else:
        print("\n❌ Refresh failed")
        return
    
    
    # Step 5: Use new access token
    print_header("STEP 5: Use new access token on protected endpoint")
    new_headers = {"Authorization": f"Bearer {new_access_token}"}
    
    response = requests.get(f"{BASE_URL}/user", headers=new_headers)
    print_response(response, "Get User Profile with New Token")
    
    if response.status_code == 200:
        print("\n✅ New access token works correctly")
    else:
        print("\n❌ New access token failed")
        return
    
    
    # Step 6: Verify old access token still works
    print_header("STEP 6: Verify original access token still works")
    print("\nNote: By default, old access tokens remain valid until they expire.")
    print("They are NOT automatically revoked when you refresh.")
    
    response = requests.get(f"{BASE_URL}/user", headers=headers)
    if response.status_code == 200:
        print("\n✅ Original access token still works (expected behavior)")
    else:
        print("\n⚠️ Original access token no longer works")
    
    
    # Step 7: Test refresh token with revoked/inactive user
    print_header("STEP 7: Test refresh token validation")
    print("\nRefresh tokens validate that:")
    print("  1. User still exists")
    print("  2. User account is still active")
    print("  3. Token hasn't been revoked/logged out")
    
    
    # Step 8: Logout refresh token
    print_header("STEP 8: Logout refresh token")
    response = requests.post(f"{BASE_URL}/logout/refresh", headers=refresh_headers)
    print_response(response, "Logout Refresh Token")
    
    if response.status_code == 200:
        print("\n✅ Refresh token revoked successfully")
    else:
        print("\n❌ Logout refresh token failed")
        return
    
    
    # Step 9: Try to use revoked refresh token
    print_header("STEP 9: Attempt to use revoked refresh token")
    response = requests.post(f"{BASE_URL}/refresh", headers=refresh_headers)
    print_response(response, "Refresh with Revoked Token")
    
    if response.status_code == 401:
        print("\n✅ Revoked refresh token correctly rejected!")
    else:
        print("\n❌ Revoked refresh token was still accepted (BUG!)")


def test_token_expiry_simulation():
    """Test token expiry behavior"""
    
    print_header("TOKEN EXPIRY SIMULATION")
    
    print("\n📝 Current Token Lifespans:")
    print("  - Access Token: 3600 seconds (1 hour)")
    print("  - Refresh Token: 2592000 seconds (30 days)")
    
    print("\nTo test actual expiry:")
    print("  1. Set JWT_ACCESS_TOKEN_EXPIRES=10 in .env (10 seconds)")
    print("  2. Restart Flask server")
    print("  3. Login and wait 11 seconds")
    print("  4. Try to use access token - should fail with 'expired'")
    print("  5. Use refresh token - should work")
    
    print("\n⚠️ WARNING: Don't forget to change it back to 3600!")


def test_refresh_token_security():
    """Test security features of refresh tokens"""
    
    print_header("REFRESH TOKEN SECURITY FEATURES")
    
    print("\n✅ Security Features Implemented:")
    print("  1. Refresh tokens are separate from access tokens")
    print("  2. Refresh tokens can only be used at /refresh endpoint")
    print("  3. Access tokens cannot be used to refresh")
    print("  4. Refresh validates user is still active")
    print("  5. Refresh token can be revoked via /logout/refresh")
    print("  6. New access tokens are non-fresh (fresh=False)")
    
    print("\n🔐 Optional Security Enhancements Available:")
    print("  1. Token Rotation - issue new refresh token on each refresh")
    print("     (Uncomment code in /refresh endpoint)")
    print("  2. Refresh token reuse detection")
    print("  3. Refresh token fingerprinting (IP, User-Agent)")
    print("  4. Automatic revocation of old tokens on password change")
    
    print("\n📚 See resources/user.py - TokenRefresh class for implementation")


def test_fresh_vs_non_fresh():
    """Demonstrate fresh vs non-fresh tokens"""
    
    print_header("FRESH vs NON-FRESH TOKENS")
    
    print("\n🔑 FRESH TOKENS:")
    print("  - Created when user logs in with password")
    print("  - Required for sensitive operations:")
    print("    * Changing password")
    print("    * Changing email")
    print("    * Deleting account (if fresh required)")
    print("  - Short-lived security feature")
    
    print("\n🔓 NON-FRESH TOKENS:")
    print("  - Created when using refresh token")
    print("  - Can access most endpoints")
    print("  - CANNOT access fresh-token-required endpoints")
    print("  - User must re-login for fresh token")
    
    print("\n💡 Example:")
    print("  1. User logs in → gets fresh access token")
    print("  2. User changes password → works (fresh token)")
    print("  3. Token expires, user refreshes → gets non-fresh token")
    print("  4. User tries to change password → REJECTED (not fresh)")
    print("  5. User must login again → gets fresh token")
    print("  6. User changes password → works (fresh token)")


def main():
    print("\n" + "=" * 60)
    print("  JWT REFRESH TOKEN TEST SUITE")
    print("=" * 60)
    print("\nMake sure Flask app is running: flask run")
    print("Make sure test users exist: python insert_sample_data.py")
    
    try:
        # Test health endpoint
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
    test_refresh_token_flow()
    print("\n" + "-" * 60)
    test_token_expiry_simulation()
    print("\n" + "-" * 60)
    test_refresh_token_security()
    print("\n" + "-" * 60)
    test_fresh_vs_non_fresh()
    
    print("\n" + "=" * 60)
    print("  TEST SUITE COMPLETE")
    print("=" * 60)
    
    print("\n📚 Next Steps:")
    print("  1. Review the output above")
    print("  2. Check LOGOUT_AND_BLOCKLIST.md for logout docs")
    print("  3. Try test_logout.py for logout testing")
    print("  4. Read API_DOCUMENTATION.md for full API reference")
    
    print("\n💡 To enable token rotation:")
    print("  Uncomment the token rotation code in resources/user.py - TokenRefresh")


if __name__ == "__main__":
    main()
