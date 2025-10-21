"""
Test script to demonstrate 404 handling for models in database

This script shows how the API handles:
1. Finding models by ID
2. Returning 404 when models don't exist
3. Validating foreign keys
"""

import requests

BASE_URL = "http://127.0.0.1:5000"


def test_get_existing_store():
    """Test getting an existing store"""
    print("\n1. Testing GET existing store (ID: 1)...")
    response = requests.get(f"{BASE_URL}/store/1")
    if response.status_code == 200:
        print(f"✓ Success: {response.json()}")
    else:
        print(f"✗ Failed: {response.status_code} - {response.json()}")


def test_get_nonexistent_store():
    """Test getting a non-existent store"""
    print("\n2. Testing GET non-existent store (ID: 999)...")
    response = requests.get(f"{BASE_URL}/store/999")
    if response.status_code == 404:
        print(f"✓ Correctly returned 404: {response.json()}")
    else:
        print(f"✗ Unexpected response: {response.status_code} - {response.json()}")


def test_get_existing_item():
    """Test getting an existing item"""
    print("\n3. Testing GET existing item (ID: 1)...")
    response = requests.get(f"{BASE_URL}/item/1")
    if response.status_code == 200:
        print(f"✓ Success: {response.json()}")
    else:
        print(f"✗ Failed: {response.status_code} - {response.json()}")


def test_get_nonexistent_item():
    """Test getting a non-existent item"""
    print("\n4. Testing GET non-existent item (ID: 999)...")
    response = requests.get(f"{BASE_URL}/item/999")
    if response.status_code == 404:
        print(f"✓ Correctly returned 404: {response.json()}")
    else:
        print(f"✗ Unexpected response: {response.status_code} - {response.json()}")


def test_create_item_with_invalid_store():
    """Test creating an item with non-existent store"""
    print("\n5. Testing POST item with invalid store_id (999)...")
    response = requests.post(
        f"{BASE_URL}/item",
        json={"name": "Test Item", "price": 10.00, "store_id": 999}
    )
    if response.status_code == 404:
        print(f"✓ Correctly returned 404: {response.json()}")
    else:
        print(f"✗ Unexpected response: {response.status_code} - {response.json()}")


def test_update_item_with_invalid_store():
    """Test updating an item with non-existent store"""
    print("\n6. Testing PUT item with invalid store_id (999)...")
    response = requests.put(
        f"{BASE_URL}/item/1",
        json={"store_id": 999}
    )
    if response.status_code == 404:
        print(f"✓ Correctly returned 404: {response.json()}")
    else:
        print(f"✗ Unexpected response: {response.status_code} - {response.json()}")


def test_update_nonexistent_item():
    """Test updating a non-existent item"""
    print("\n7. Testing PUT non-existent item (ID: 999)...")
    response = requests.put(
        f"{BASE_URL}/item/999",
        json={"name": "Updated Name"}
    )
    if response.status_code == 404:
        print(f"✓ Correctly returned 404: {response.json()}")
    else:
        print(f"✗ Unexpected response: {response.status_code} - {response.json()}")


def test_delete_nonexistent_item():
    """Test deleting a non-existent item"""
    print("\n8. Testing DELETE non-existent item (ID: 999)...")
    response = requests.delete(f"{BASE_URL}/item/999")
    if response.status_code == 404:
        print(f"✓ Correctly returned 404: {response.json()}")
    else:
        print(f"✗ Unexpected response: {response.status_code} - {response.json()}")


def test_get_items_from_nonexistent_store():
    """Test getting items from non-existent store"""
    print("\n9. Testing GET items from non-existent store (ID: 999)...")
    response = requests.get(f"{BASE_URL}/store/999/item")
    if response.status_code == 404:
        print(f"✓ Correctly returned 404: {response.json()}")
    else:
        print(f"✗ Unexpected response: {response.status_code} - {response.json()}")


def main():
    print("="*60)
    print("Testing 404 Error Handling - Models in Database")
    print("="*60)
    print("\nMake sure the Flask app is running on http://127.0.0.1:5000")
    print("Run: flask run")
    
    try:
        # Test if server is running
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("\n✗ Server is not running or not responding correctly!")
            return
        
        print("\n✓ Server is running!")
        
        # Run all tests
        test_get_existing_store()
        test_get_nonexistent_store()
        test_get_existing_item()
        test_get_nonexistent_item()
        test_create_item_with_invalid_store()
        test_update_item_with_invalid_store()
        test_update_nonexistent_item()
        test_delete_nonexistent_item()
        test_get_items_from_nonexistent_store()
        
        print("\n" + "="*60)
        print("All tests completed!")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Cannot connect to server!")
        print("Make sure Flask is running: flask run")


if __name__ == "__main__":
    main()
