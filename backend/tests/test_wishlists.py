"""
Tests for Wishlists endpoints
"""
import pytest
from uuid import uuid4, UUID
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from models.clients import Client
from models.products import Product, Category

API_PREFIX = "/api/v1"


class TestWishlistCRUD:
    """Test Wishlist CRUD operations"""

    @pytest.fixture
    def client_id(self, client: TestClient, db: Session):
        """Create a client for wishlist tests."""
        client_data = {
            "email": f"wishlist-{uuid4().hex[:8]}@test.com",
            "first_name": "Wishlist",
            "last_name": "Tester",
            "password": "SecurePass123!",
            "phone": "+1234567890"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        return response.json()["id"]

    def test_create_wishlist(self, client: TestClient, db: Session, client_id: str):
        """Test creating a new wishlist."""
        wishlist_data = {
            "client_id": client_id,
            "name": "My Favorites",
            "description": "Products I love",
            "is_public": False,
            "is_default": True
        }
        response = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "My Favorites"
        assert data["is_default"] is True
        assert "id" in data

    def test_create_duplicate_wishlist_name(self, client: TestClient, db: Session, client_id: str):
        """Test creating wishlists with same name for same client."""
        wishlist_data = {
            "client_id": client_id,
            "name": "Holiday Gifts",
            "is_public": False
        }
        # Create first wishlist
        response1 = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
        assert response1.status_code == 200
        
        # Create second wishlist with same name - should be allowed
        response2 = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
        assert response2.status_code == 200

    def test_get_wishlists(self, client: TestClient, db: Session, client_id: str):
        """Test getting list of wishlists."""
        # Create multiple wishlists
        for i in range(3):
            wishlist_data = {
                "client_id": client_id,
                "name": f"Wishlist {i}",
                "is_public": False
            }
            client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
        
        response = client.get(f"{API_PREFIX}/wishlists/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3

    def test_get_wishlist_by_id(self, client: TestClient, db: Session, client_id: str):
        """Test getting a specific wishlist by ID."""
        wishlist_data = {
            "client_id": client_id,
            "name": "Birthday Ideas",
            "description": "Gift ideas for my birthday"
        }
        create_response = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
        wishlist_id = create_response.json()["id"]
        
        response = client.get(f"{API_PREFIX}/wishlists/{wishlist_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == wishlist_id
        assert data["name"] == "Birthday Ideas"

    def test_get_wishlist_not_found(self, client: TestClient, db: Session):
        """Test getting non-existent wishlist returns 404."""
        fake_id = str(uuid4())
        response = client.get(f"{API_PREFIX}/wishlists/{fake_id}")
        assert response.status_code == 404

    def test_update_wishlist(self, client: TestClient, db: Session, client_id: str):
        """Test updating a wishlist."""
        wishlist_data = {
            "client_id": client_id,
            "name": "Old Name",
            "is_public": False
        }
        create_response = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
        wishlist_id = create_response.json()["id"]
        
        update_data = {
            "name": "New Name",
            "description": "Updated description",
            "is_public": True
        }
        response = client.put(f"{API_PREFIX}/wishlists/{wishlist_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "New Name"
        assert data["is_public"] is True

    def test_update_wishlist_not_found(self, client: TestClient, db: Session):
        """Test updating non-existent wishlist returns 404."""
        fake_id = str(uuid4())
        update_data = {"name": "Updated Name"}
        response = client.put(f"{API_PREFIX}/wishlists/{fake_id}", json=update_data)
        assert response.status_code == 404

    def test_delete_wishlist(self, client: TestClient, db: Session, client_id: str):
        """Test deleting a wishlist."""
        wishlist_data = {
            "client_id": client_id,
            "name": "To Delete"
        }
        create_response = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
        wishlist_id = create_response.json()["id"]
        
        response = client.delete(f"{API_PREFIX}/wishlists/{wishlist_id}")
        assert response.status_code == 200
        
        # Verify it's deleted
        get_response = client.get(f"{API_PREFIX}/wishlists/{wishlist_id}")
        assert get_response.status_code == 404

    def test_delete_wishlist_not_found(self, client: TestClient, db: Session):
        """Test deleting non-existent wishlist returns 404."""
        fake_id = str(uuid4())
        response = client.delete(f"{API_PREFIX}/wishlists/{fake_id}")
        assert response.status_code == 404


class TestWishlistItemCRUD:
    """Test Wishlist Item CRUD operations"""

    @pytest.fixture
    def setup_wishlist_and_product(self, client: TestClient, db: Session):
        """Create client, wishlist, and product for item tests."""
        # Create client
        client_data = {
            "email": f"item-{uuid4().hex[:8]}@test.com",
            "first_name": "Item",
            "last_name": "Tester",
            "password": "SecurePass123!",
            "phone": "+1234567890"
        }
        client_resp = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = client_resp.json()["id"]
        
        # Create wishlist
        wishlist_data = {
            "client_id": client_id,
            "name": "Test Wishlist"
        }
        wishlist_resp = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
        wishlist_id = wishlist_resp.json()["id"]
        
        # Create category and product directly in DB
        category = Category(
            name=f"Wishlist Cat {uuid4().hex[:8]}",
            slug=f"wishlist-cat-{uuid4().hex[:8]}"
        )
        db.add(category)
        db.commit()
        
        product = Product(
            name=f"Wishlist Product {uuid4().hex[:8]}",
            slug=f"wishlist-prod-{uuid4().hex[:8]}",
            category_id=UUID(str(category.id)) if category.id else category.id,
            price=99.99,
            sku=f"WISH-{uuid4().hex[:8]}"
        )
        db.add(product)
        db.commit()
        
        return {
            "wishlist_id": wishlist_id,
            "product_id": str(product.id)
        }

    def test_add_item_to_wishlist(self, client: TestClient, db: Session, setup_wishlist_and_product: dict):
        """Test adding an item to a wishlist."""
        item_data = {
            "wishlist_id": setup_wishlist_and_product["wishlist_id"],
            "product_id": setup_wishlist_and_product["product_id"],
            "quantity": 1,
            "priority": 3,
            "notes": "Want this for Christmas",
            "added_at": datetime.utcnow().isoformat()
        }
        response = client.post(
            f"{API_PREFIX}/wishlists/{setup_wishlist_and_product['wishlist_id']}/items/",
            json=item_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["quantity"] == 1
        assert data["priority"] == 3
        assert "id" in data

    def test_add_item_to_nonexistent_wishlist(self, client: TestClient, db: Session):
        """Test adding item to non-existent wishlist returns 404."""
        fake_wishlist_id = str(uuid4())
        fake_product_id = str(uuid4())
        item_data = {
            "wishlist_id": fake_wishlist_id,
            "product_id": fake_product_id,
            "quantity": 1,
            "priority": 1,
            "added_at": datetime.utcnow().isoformat()
        }
        response = client.post(
            f"{API_PREFIX}/wishlists/{fake_wishlist_id}/items/",
            json=item_data
        )
        assert response.status_code == 404

    def test_remove_wishlist_item(self, client: TestClient, db: Session, setup_wishlist_and_product: dict):
        """Test removing an item from a wishlist."""
        # Add item first
        item_data = {
            "wishlist_id": setup_wishlist_and_product["wishlist_id"],
            "product_id": setup_wishlist_and_product["product_id"],
            "quantity": 1,
            "priority": 1,
            "added_at": datetime.utcnow().isoformat()
        }
        add_response = client.post(
            f"{API_PREFIX}/wishlists/{setup_wishlist_and_product['wishlist_id']}/items/",
            json=item_data
        )
        item_id = add_response.json()["id"]
        
        # Remove item
        response = client.delete(f"{API_PREFIX}/wishlist-items/{item_id}")
        assert response.status_code == 200

    def test_remove_wishlist_item_not_found(self, client: TestClient, db: Session):
        """Test removing non-existent item returns 404."""
        fake_id = str(uuid4())
        response = client.delete(f"{API_PREFIX}/wishlist-items/{fake_id}")
        assert response.status_code == 404


class TestWishlistEdgeCases:
    """Test edge cases and validations"""

    @pytest.fixture
    def client_id(self, client: TestClient, db: Session):
        """Create a client for edge case tests."""
        client_data = {
            "email": f"edge-{uuid4().hex[:8]}@test.com",
            "first_name": "Edge",
            "last_name": "Case",
            "password": "SecurePass123!",
            "phone": "+1234567890"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        return response.json()["id"]

    def test_wishlist_with_long_name(self, client: TestClient, db: Session, client_id: str):
        """Test creating wishlist with maximum length name."""
        long_name = "A" * 255
        wishlist_data = {
            "client_id": client_id,
            "name": long_name
        }
        response = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
        assert response.status_code == 200
        assert response.json()["name"] == long_name

    def test_wishlist_public_visibility(self, client: TestClient, db: Session, client_id: str):
        """Test creating public and private wishlists."""
        # Public wishlist
        public_data = {
            "client_id": client_id,
            "name": "Public Wishlist",
            "is_public": True
        }
        public_response = client.post(f"{API_PREFIX}/wishlists/", json=public_data)
        assert public_response.status_code == 200
        assert public_response.json()["is_public"] is True
        
        # Private wishlist
        private_data = {
            "client_id": client_id,
            "name": "Private Wishlist",
            "is_public": False
        }
        private_response = client.post(f"{API_PREFIX}/wishlists/", json=private_data)
        assert private_response.status_code == 200
        assert private_response.json()["is_public"] is False

    def test_multiple_default_wishlists(self, client: TestClient, db: Session, client_id: str):
        """Test creating multiple default wishlists."""
        # Create first default wishlist
        wishlist1_data = {
            "client_id": client_id,
            "name": "Default 1",
            "is_default": True
        }
        response1 = client.post(f"{API_PREFIX}/wishlists/", json=wishlist1_data)
        assert response1.status_code == 200
        
        # Create second default wishlist - should be allowed (business logic might prevent this)
        wishlist2_data = {
            "client_id": client_id,
            "name": "Default 2",
            "is_default": True
        }
        response2 = client.post(f"{API_PREFIX}/wishlists/", json=wishlist2_data)
        assert response2.status_code == 200


class TestWishlistBulkOperations:
    """Test bulk operations for wishlists"""

    @pytest.fixture
    def client_id(self, client: TestClient, db: Session):
        """Create a client for bulk tests."""
        client_data = {
            "email": f"bulk-{uuid4().hex[:8]}@test.com",
            "first_name": "Bulk",
            "last_name": "Tester",
            "password": "SecurePass123!",
            "phone": "+1234567890"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        return response.json()["id"]

    def test_bulk_create_wishlists(self, client: TestClient, db: Session, client_id: str):
        """Test creating multiple wishlists at once."""
        wishlists_data = [
            {
                "client_id": client_id,
                "name": f"Bulk Wishlist {i}",
                "is_public": False
            }
            for i in range(3)
        ]
        response = client.post(f"{API_PREFIX}/wishlists/bulk", json=wishlists_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_bulk_update_wishlists(self, client: TestClient, db: Session, client_id: str):
        """Test updating multiple wishlists at once."""
        # Create wishlists first
        created_ids = []
        for i in range(3):
            wishlist_data = {
                "client_id": client_id,
                "name": f"Original {i}"
            }
            resp = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
            created_ids.append(resp.json()["id"])
        
        # Bulk update
        updates = [
            {
                "id": created_ids[i],
                "name": f"Updated {i}"
            }
            for i in range(3)
        ]
        response = client.put(f"{API_PREFIX}/wishlists/bulk", json=updates)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all("Updated" in item["name"] for item in data)

    def test_bulk_delete_wishlists(self, client: TestClient, db: Session, client_id: str):
        """Test deleting multiple wishlists at once."""
        # Create wishlists first
        created_ids = []
        for i in range(3):
            wishlist_data = {
                "client_id": client_id,
                "name": f"To Delete {i}"
            }
            resp = client.post(f"{API_PREFIX}/wishlists/", json=wishlist_data)
            created_ids.append(resp.json()["id"])
        
        # Bulk delete
        response = client.delete(
            f"{API_PREFIX}/wishlists/bulk",
            params={"ids": created_ids}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["deleted_count"] == 3
