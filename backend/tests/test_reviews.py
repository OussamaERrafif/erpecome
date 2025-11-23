"""
Tests for Reviews endpoints
"""
import pytest
from uuid import uuid4, UUID
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from models.clients import Client
from models.addresses import Address
from models.products import Product, Category
from models.orders import Order

API_PREFIX = "/api/v1"


class TestReviewCRUD:
    """Test Review CRUD operations"""

    @pytest.fixture
    def setup_data(self, client: TestClient, db: Session):
        """Create client, product, and order for review tests."""
        # Create client
        client_data = {
            "email": f"review-{uuid4().hex[:8]}@test.com",
            "first_name": "Review",
            "last_name": "Tester",
            "password": "SecurePass123!",
            "phone": "+1234567890"
        }
        client_resp = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = client_resp.json()["id"]
        
        # Create addresses for order
        shipping_address = Address(
            client_id=UUID(client_id) if isinstance(client_id, str) else client_id,
            address_type="shipping",
            first_name="Review",
            last_name="Tester",
            address_line_1="123 Review St",
            city="Review City",
            state="RC",
            postal_code="12345",
            country="USA"
        )
        db.add(shipping_address)
        db.commit()
        shipping_address_id = str(shipping_address.id)
        
        billing_address = Address(
            client_id=UUID(client_id) if isinstance(client_id, str) else client_id,
            address_type="billing",
            first_name="Review",
            last_name="Tester",
            address_line_1="123 Review St",
            city="Review City",
            state="RC",
            postal_code="12345",
            country="USA"
        )
        db.add(billing_address)
        db.commit()
        billing_address_id = str(billing_address.id)
        
        # Create category and product
        category = Category(
            name=f"Review Cat {uuid4().hex[:8]}",
            slug=f"review-cat-{uuid4().hex[:8]}"
        )
        db.add(category)
        db.commit()
        
        product = Product(
            name=f"Review Product {uuid4().hex[:8]}",
            slug=f"review-prod-{uuid4().hex[:8]}",
            category_id=UUID(str(category.id)) if category.id else category.id,
            price=99.99,
            sku=f"REV-{uuid4().hex[:8]}"
        )
        db.add(product)
        db.commit()
        product_id = str(product.id)
        
        # Create order
        order_data = {
            "client_id": client_id,
            "order_number": f"REV-ORD-{uuid4().hex[:8]}",
            "order_status": "delivered",
            "payment_status": "completed",
            "fulfillment_status": "fulfilled",
            "customer_email": client_data["email"],
            "shipping_address_id": shipping_address_id,
            "billing_address_id": billing_address_id,
            "subtotal_amount": "99.99",
            "total_amount": "99.99"
        }
        order_resp = client.post(f"{API_PREFIX}/orders/", json=order_data)
        order_id = order_resp.json()["id"]
        
        return {
            "client_id": client_id,
            "product_id": product_id,
            "order_id": order_id
        }

    def test_create_review(self, client: TestClient, db: Session, setup_data: dict):
        """Test creating a new review."""
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "order_id": setup_data["order_id"],
            "rating": 5,
            "title": "Excellent product!",
            "content": "This product exceeded my expectations. Highly recommend!",
            "is_verified_purchase": True
        }
        response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        assert response.status_code == 200
        data = response.json()
        assert data["rating"] == 5
        assert data["title"] == "Excellent product!"
        assert data["is_verified_purchase"] is True
        assert "id" in data

    def test_create_review_without_order(self, client: TestClient, db: Session, setup_data: dict):
        """Test creating a review without associated order."""
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 4,
            "title": "Good product",
            "content": "Pretty good overall, works as expected.",
            "is_verified_purchase": False
        }
        response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        assert response.status_code == 200
        data = response.json()
        assert data["rating"] == 4
        assert data["is_verified_purchase"] is False

    def test_get_reviews(self, client: TestClient, db: Session, setup_data: dict):
        """Test getting list of reviews."""
        # Create multiple reviews
        for i in range(3):
            review_data = {
                "product_id": setup_data["product_id"],
                "client_id": setup_data["client_id"],
                "rating": 5 - i,
                "content": f"Review content {i}"
            }
            client.post(f"{API_PREFIX}/reviews/", json=review_data)
        
        response = client.get(f"{API_PREFIX}/reviews/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3

    def test_get_review_by_id(self, client: TestClient, db: Session, setup_data: dict):
        """Test getting a specific review by ID."""
        # Create review
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 5,
            "title": "Amazing!",
            "content": "Simply the best product ever!"
        }
        create_response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        review_id = create_response.json()["id"]
        
        # Get review
        response = client.get(f"{API_PREFIX}/reviews/{review_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == review_id
        assert data["title"] == "Amazing!"

    def test_get_review_not_found(self, client: TestClient, db: Session):
        """Test getting non-existent review returns 404."""
        fake_id = str(uuid4())
        response = client.get(f"{API_PREFIX}/reviews/{fake_id}")
        assert response.status_code == 404

    def test_update_review(self, client: TestClient, db: Session, setup_data: dict):
        """Test updating a review."""
        # Create review
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 4,
            "title": "Good",
            "content": "It's okay"
        }
        create_response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        review_id = create_response.json()["id"]
        
        # Update review
        update_data = {
            "title": "Actually Great!",
            "content": "After using it more, I love it!"
        }
        response = client.put(f"{API_PREFIX}/reviews/{review_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Actually Great!"
        assert data["content"] == "After using it more, I love it!"

    def test_update_review_not_found(self, client: TestClient, db: Session):
        """Test updating non-existent review returns 404."""
        fake_id = str(uuid4())
        update_data = {"title": "Updated"}
        response = client.put(f"{API_PREFIX}/reviews/{fake_id}", json=update_data)
        assert response.status_code == 404

    def test_delete_review(self, client: TestClient, db: Session, setup_data: dict):
        """Test deleting a review."""
        # Create review
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 3,
            "content": "Meh"
        }
        create_response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        review_id = create_response.json()["id"]
        
        # Delete review
        response = client.delete(f"{API_PREFIX}/reviews/{review_id}")
        assert response.status_code == 200
        
        # Verify deleted
        get_response = client.get(f"{API_PREFIX}/reviews/{review_id}")
        assert get_response.status_code == 404

    def test_delete_review_not_found(self, client: TestClient, db: Session):
        """Test deleting non-existent review returns 404."""
        fake_id = str(uuid4())
        response = client.delete(f"{API_PREFIX}/reviews/{fake_id}")
        assert response.status_code == 404


class TestReviewEdgeCases:
    """Test edge cases and validations"""

    @pytest.fixture
    def setup_data(self, client: TestClient, db: Session):
        """Setup data for edge case tests."""
        # Create client
        client_data = {
            "email": f"edge-{uuid4().hex[:8]}@test.com",
            "first_name": "Edge",
            "last_name": "Case",
            "password": "SecurePass123!",
            "phone": "+1234567890"
        }
        client_resp = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = client_resp.json()["id"]
        
        # Create category and product
        category = Category(
            name=f"Edge Cat {uuid4().hex[:8]}",
            slug=f"edge-cat-{uuid4().hex[:8]}"
        )
        db.add(category)
        db.commit()
        
        product = Product(
            name=f"Edge Product {uuid4().hex[:8]}",
            slug=f"edge-prod-{uuid4().hex[:8]}",
            category_id=UUID(str(category.id)) if category.id else category.id,
            price=49.99,
            sku=f"EDGE-{uuid4().hex[:8]}"
        )
        db.add(product)
        db.commit()
        
        return {
            "client_id": client_id,
            "product_id": str(product.id)
        }

    def test_review_rating_out_of_range_high(self, client: TestClient, db: Session, setup_data: dict):
        """Test review with rating above 5 fails validation."""
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 6,
            "content": "Too enthusiastic"
        }
        response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        assert response.status_code == 422

    def test_review_rating_out_of_range_low(self, client: TestClient, db: Session, setup_data: dict):
        """Test review with rating below 1 fails validation."""
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 0,
            "content": "Invalid rating"
        }
        response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        assert response.status_code == 422

    def test_review_with_images(self, client: TestClient, db: Session, setup_data: dict):
        """Test creating review with image URLs."""
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 5,
            "content": "Great product! See photos.",
            "images": [
                "https://example.com/review1.jpg",
                "https://example.com/review2.jpg"
            ]
        }
        response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data["images"]) == 2

    def test_review_with_pros_and_cons(self, client: TestClient, db: Session, setup_data: dict):
        """Test review with pros and cons lists."""
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 4,
            "content": "Overall good with some issues",
            "pros": ["Fast shipping", "Good quality", "Fair price"],
            "cons": ["Packaging could be better"]
        }
        response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data["pros"]) == 3
        assert len(data["cons"]) == 1

    def test_review_status_pending_by_default(self, client: TestClient, db: Session, setup_data: dict):
        """Test that reviews default to pending status."""
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 5,
            "content": "Great!"
        }
        response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "pending"

    def test_review_helpful_votes_default_zero(self, client: TestClient, db: Session, setup_data: dict):
        """Test that helpful votes default to zero."""
        review_data = {
            "product_id": setup_data["product_id"],
            "client_id": setup_data["client_id"],
            "rating": 5,
            "content": "Awesome!"
        }
        response = client.post(f"{API_PREFIX}/reviews/", json=review_data)
        assert response.status_code == 200
        data = response.json()
        assert data["helpful_votes"] == 0
        assert data["total_votes"] == 0


class TestReviewBulkOperations:
    """Test bulk operations for reviews"""

    @pytest.fixture
    def setup_data(self, client: TestClient, db: Session):
        """Setup data for bulk tests."""
        # Create client
        client_data = {
            "email": f"bulk-{uuid4().hex[:8]}@test.com",
            "first_name": "Bulk",
            "last_name": "Reviewer",
            "password": "SecurePass123!",
            "phone": "+1234567890"
        }
        client_resp = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = client_resp.json()["id"]
        
        # Create category and product
        category = Category(
            name=f"Bulk Cat {uuid4().hex[:8]}",
            slug=f"bulk-cat-{uuid4().hex[:8]}"
        )
        db.add(category)
        db.commit()
        
        product = Product(
            name=f"Bulk Product {uuid4().hex[:8]}",
            slug=f"bulk-prod-{uuid4().hex[:8]}",
            category_id=UUID(str(category.id)) if category.id else category.id,
            price=29.99,
            sku=f"BULK-{uuid4().hex[:8]}"
        )
        db.add(product)
        db.commit()
        
        return {
            "client_id": client_id,
            "product_id": str(product.id)
        }

    def test_bulk_create_reviews(self, client: TestClient, db: Session, setup_data: dict):
        """Test creating multiple reviews at once."""
        reviews_data = [
            {
                "product_id": setup_data["product_id"],
                "client_id": setup_data["client_id"],
                "rating": 5,
                "content": "Excellent product!"
            },
            {
                "product_id": setup_data["product_id"],
                "client_id": setup_data["client_id"],
                "rating": 4,
                "content": "Very good, would buy again"
            },
            {
                "product_id": setup_data["product_id"],
                "client_id": setup_data["client_id"],
                "rating": 5,
                "content": "Perfect!"
            }
        ]
        
        response = client.post(f"{API_PREFIX}/reviews/bulk", json=reviews_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all("id" in review for review in data)

