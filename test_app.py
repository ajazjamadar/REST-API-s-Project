import pytest
from app import create_app
from db import db


@pytest.fixture
def app():
    """Create application for testing"""
    app = create_app("testing")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


class TestHealthCheck:
    """Test health check endpoint"""
    
    def test_health_check(self, client):
        """Test health check returns 200"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json["status"] == "healthy"


class TestStoreEndpoints:
    """Test store CRUD operations"""
    
    def test_get_all_stores_empty(self, client):
        """Test getting all stores when none exist"""
        response = client.get("/store")
        assert response.status_code == 200
        assert response.json == []
    
    def test_create_store(self, client):
        """Test creating a new store"""
        response = client.post(
            "/store",
            json={"name": "Test Store"}
        )
        assert response.status_code == 201
        assert response.json["name"] == "Test Store"
        assert "id" in response.json
    
    def test_create_store_missing_name(self, client):
        """Test creating store without name fails"""
        response = client.post(
            "/store",
            json={}
        )
        assert response.status_code == 422
    
    def test_get_store_by_id(self, client):
        """Test getting a specific store"""
        # Create store first
        create_response = client.post(
            "/store",
            json={"name": "Test Store"}
        )
        store_id = create_response.json["id"]
        
        # Get the store
        response = client.get(f"/store/{store_id}")
        assert response.status_code == 200
        assert response.json["id"] == store_id
    
    def test_delete_store(self, client):
        """Test deleting a store"""
        # Create store first
        create_response = client.post(
            "/store",
            json={"name": "Test Store"}
        )
        store_id = create_response.json["id"]
        
        # Delete the store
        response = client.delete(f"/store/{store_id}")
        assert response.status_code == 204
        
        # Verify it's deleted
        get_response = client.get(f"/store/{store_id}")
        assert get_response.status_code == 404


class TestItemEndpoints:
    """Test item CRUD operations"""
    
    def test_create_item(self, client):
        """Test creating a new item"""
        # Create store first
        store_response = client.post(
            "/store",
            json={"name": "Test Store"}
        )
        store_id = store_response.json["id"]
        
        # Create item
        response = client.post(
            "/item",
            json={
                "name": "Test Item",
                "price": 9.99,
                "store_id": store_id
            }
        )
        assert response.status_code == 201
        assert response.json["name"] == "Test Item"
        assert response.json["price"] == 9.99
    
    def test_create_item_invalid_price(self, client):
        """Test creating item with invalid price fails"""
        # Create store first
        store_response = client.post(
            "/store",
            json={"name": "Test Store"}
        )
        store_id = store_response.json["id"]
        
        # Try to create item with negative price
        response = client.post(
            "/item",
            json={
                "name": "Test Item",
                "price": -5.00,
                "store_id": store_id
            }
        )
        assert response.status_code == 422
    
    def test_update_item(self, client):
        """Test updating an item"""
        # Create store
        store_response = client.post(
            "/store",
            json={"name": "Test Store"}
        )
        store_id = store_response.json["id"]
        
        # Create item
        item_response = client.post(
            "/item",
            json={
                "name": "Test Item",
                "price": 9.99,
                "store_id": store_id
            }
        )
        item_id = item_response.json["id"]
        
        # Update item
        response = client.put(
            f"/item/{item_id}",
            json={"price": 19.99}
        )
        assert response.status_code == 200
        assert response.json["price"] == 19.99
    
    def test_get_items_by_store(self, client):
        """Test getting all items in a store"""
        # Create store
        store_response = client.post(
            "/store",
            json={"name": "Test Store"}
        )
        store_id = store_response.json["id"]
        
        # Create items
        client.post(
            "/item",
            json={"name": "Item 1", "price": 9.99, "store_id": store_id}
        )
        client.post(
            "/item",
            json={"name": "Item 2", "price": 19.99, "store_id": store_id}
        )
        
        # Get items by store
        response = client.get(f"/store/{store_id}/item")
        assert response.status_code == 200
        assert len(response.json) == 2
