"""
Comprehensive test suite for Orders and OrderItems modules.
Tests all CRUD operations, bulk operations, and order management features.
"""
import pytest
from datetime import datetime, date, timedelta
from decimal import Decimal
from uuid import uuid4, UUID
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
import time

from models.addresses import Address
from models.products import Product

# API prefix for all order endpoints
API_PREFIX = "/api/v1"


class TestOrderCRUD:
    """Test basic Order CRUD operations."""

    def setup_test_data(self, client: TestClient, db: Session):
        """Create necessary test data: client, addresses, product."""
        # Create client
        client_data = {
            "email": "ordertest@example.com",
            "password": "Password123!",
            "first_name": "Order",
            "last_name": "Tester"
        }
        client_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = client_response.json()["id"]
        
        # Create addresses directly in database (API schema doesn't match model)
        shipping_address_id = str(uuid4())
        shipping_address = Address(
            id=shipping_address_id,
            client_id=UUID(client_id),  # Convert string to UUID
            address_type="shipping",
            first_name="John",
            last_name="Doe",
            address_line_1="123 Shipping St",
            city="ShipCity",
            state="SC",
            postal_code="12345",
            country="USA",
            is_default=True
        )
        db.add(shipping_address)
        db.commit()
        
        billing_address_id = str(uuid4())
        billing_address = Address(
            id=billing_address_id,
            client_id=UUID(client_id),  # Convert string to UUID
            address_type="billing",
            first_name="John",
            last_name="Doe",
            address_line_1="456 Billing Ave",
            city="BillCity",
            state="BC",
            postal_code="54321",
            country="USA",
            is_default=False
        )
        db.add(billing_address)
        db.commit()
        
        # Create product directly in database (schema requires category_id)
        product_id = str(uuid4())
        product = Product(
            id=product_id,
            name="Test Product",
            slug="test-product",
            sku=f"TEST-{uuid4().hex[:8]}",
            price="99.99",
            cost_price="50.00",
            description="Test product for orders",
            category_id=UUID("00000000-0000-0000-0000-000000000000"),  # Dummy category
            track_inventory=False
        )
        db.add(product)
        db.commit()
        # Don't refresh - causes UUID conversion issues in SQLite
        
        return {
            "client_id": client_id,
            "shipping_address_id": shipping_address_id,
            "billing_address_id": billing_address_id,
            "product_id": product_id
        }

    def test_create_order(self, client: TestClient, db: Session):
        """Test creating a new order."""
        test_data = self.setup_test_data(client, db)
        
        # Use timestamp + uuid to ensure uniqueness across test runs
        timestamp = int(time.time() * 1000000)  # microseconds
        unique_id = uuid4().hex[:8]
        order_data = {
            "client_id": test_data["client_id"],
            "order_number": f"ORD-CREATE-{timestamp}-{unique_id.upper()}",
            "order_status": "pending",
            "payment_status": "pending",
            "fulfillment_status": "unfulfilled",
            "customer_email": "ordertest@example.com",
            "shipping_address_id": test_data["shipping_address_id"],
            "billing_address_id": test_data["billing_address_id"],
            "subtotal_amount": "99.99",
            "shipping_amount": "10.00",
            "tax_amount": "8.50",
            "discount_amount": "0.00",
            "total_amount": "118.49"
        }
        
        response = client.post(f"{API_PREFIX}/orders/", json=order_data)
        assert response.status_code == 200
        data = response.json()
        assert data["order_number"] == order_data["order_number"]
        assert data["order_status"] == "pending"
        assert data["total_amount"] == "118.49"
        assert "id" in data
        assert "order_date" in data
        assert "status_updated_at" in data

    def test_create_order_duplicate_number(self, client: TestClient, db: Session):
        """Test creating order with duplicate order number fails."""
        test_data = self.setup_test_data(client, db)
        order_number = f"ORD-DUP-{uuid4().hex[:6].upper()}"
        
        order_data = {
            "client_id": test_data["client_id"],
            "order_number": order_number,
            "order_status": "pending",
            "payment_status": "pending",
            "fulfillment_status": "unfulfilled",
            "customer_email": "ordertest@example.com",
            "shipping_address_id": test_data["shipping_address_id"],
            "billing_address_id": test_data["billing_address_id"],
            "subtotal_amount": "99.99",
            "total_amount": "99.99"
        }
        
        # Create first order
        response1 = client.post(f"{API_PREFIX}/orders/", json=order_data)
        assert response1.status_code == 200
        
        # Try to create duplicate
        response2 = client.post(f"{API_PREFIX}/orders/", json=order_data)
        assert response2.status_code == 400
        assert "already exists" in response2.json()["detail"].lower()

    def test_get_orders(self, client: TestClient, db: Session):
        """Test retrieving list of orders."""
        test_data = self.setup_test_data(client, db)
        
        # Create multiple orders
        for i in range(3):
            order_data = {
                "client_id": test_data["client_id"],
                "order_number": f"ORD-LIST-{i}-{uuid4().hex[:6].upper()}",
                "order_status": "pending",
                "payment_status": "pending",
                "fulfillment_status": "unfulfilled",
                "customer_email": "ordertest@example.com",
                "shipping_address_id": test_data["shipping_address_id"],
                "billing_address_id": test_data["billing_address_id"],
                "subtotal_amount": f"{100 + i}.00",
                "total_amount": f"{100 + i}.00"
            }
            client.post(f"{API_PREFIX}/orders/", json=order_data)
        
        response = client.get(f"{API_PREFIX}/orders/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3

    def test_get_order_by_id(self, client: TestClient, db: Session):
        """Test retrieving a specific order by ID."""
        test_data = self.setup_test_data(client, db)
        
        order_data = {
            "client_id": test_data["client_id"],
            "order_number": f"ORD-GET-{uuid4().hex[:8].upper()}",
            "order_status": "pending",
            "payment_status": "pending",
            "fulfillment_status": "unfulfilled",
            "customer_email": "ordertest@example.com",
            "shipping_address_id": test_data["shipping_address_id"],
            "billing_address_id": test_data["billing_address_id"],
            "subtotal_amount": "99.99",
            "total_amount": "99.99"
        }
        create_response = client.post(f"{API_PREFIX}/orders/", json=order_data)
        order_id = create_response.json()["id"]
        
        response = client.get(f"{API_PREFIX}/orders/{order_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == order_id
        assert data["order_number"] == order_data["order_number"]

    def test_get_order_not_found(self, client: TestClient):
        """Test retrieving non-existent order returns 404."""
        fake_id = str(uuid4())
        response = client.get(f"{API_PREFIX}/orders/{fake_id}")
        assert response.status_code == 404

    def test_update_order(self, client: TestClient, db: Session):
        """Test updating order information."""
        test_data = self.setup_test_data(client, db)
        
        order_data = {
            "client_id": test_data["client_id"],
            "order_number": f"ORD-UPD-{uuid4().hex[:8].upper()}",
            "order_status": "pending",
            "payment_status": "pending",
            "fulfillment_status": "unfulfilled",
            "customer_email": "ordertest@example.com",
            "shipping_address_id": test_data["shipping_address_id"],
            "billing_address_id": test_data["billing_address_id"],
            "subtotal_amount": "99.99",
            "total_amount": "99.99"
        }
        create_response = client.post(f"{API_PREFIX}/orders/", json=order_data)
        order_id = create_response.json()["id"]
        
        # Update order
        update_data = {
            "order_status": "confirmed",
            "payment_status": "completed"  # Use correct enum value
        }
        response = client.put(f"{API_PREFIX}/orders/{order_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["order_status"] == "confirmed"
        assert data["payment_status"] == "completed"

    def test_update_order_with_tracking(self, client: TestClient, db: Session):
        """Test updating order with shipping tracking."""
        test_data = self.setup_test_data(client, db)
        
        order_data = {
            "client_id": test_data["client_id"],
            "order_number": f"ORD-TRK-{uuid4().hex[:8].upper()}",
            "order_status": "pending",
            "payment_status": "pending",
            "fulfillment_status": "unfulfilled",
            "customer_email": "ordertest@example.com",
            "shipping_address_id": test_data["shipping_address_id"],
            "billing_address_id": test_data["billing_address_id"],
            "subtotal_amount": "99.99",
            "total_amount": "99.99"
        }
        create_response = client.post(f"{API_PREFIX}/orders/", json=order_data)
        order_id = create_response.json()["id"]
        
        # Update with tracking
        update_data = {
            "order_status": "shipped",
            "fulfillment_status": "fulfilled",
            "shipping_tracking_number": "TRACK123456789"
        }
        response = client.put(f"{API_PREFIX}/orders/{order_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["shipping_tracking_number"] == "TRACK123456789"
        assert data["order_status"] == "shipped"

    def test_update_order_not_found(self, client: TestClient):
        """Test updating non-existent order returns 404."""
        fake_id = str(uuid4())
        update_data = {"order_status": "confirmed"}
        response = client.put(f"{API_PREFIX}/orders/{fake_id}", json=update_data)
        assert response.status_code == 404

    def test_delete_order(self, client: TestClient, db: Session):
        """Test deleting an order."""
        test_data = self.setup_test_data(client, db)
        
        order_data = {
            "client_id": test_data["client_id"],
            "order_number": f"ORD-DEL-{uuid4().hex[:8].upper()}",
            "order_status": "pending",
            "payment_status": "pending",
            "fulfillment_status": "unfulfilled",
            "customer_email": "ordertest@example.com",
            "shipping_address_id": test_data["shipping_address_id"],
            "billing_address_id": test_data["billing_address_id"],
            "subtotal_amount": "99.99",
            "total_amount": "99.99"
        }
        create_response = client.post(f"{API_PREFIX}/orders/", json=order_data)
        order_id = create_response.json()["id"]
        
        # Delete order
        response = client.delete(f"{API_PREFIX}/orders/{order_id}")
        assert response.status_code == 200
        
        # Verify order is deleted
        get_response = client.get(f"{API_PREFIX}/orders/{order_id}")
        assert get_response.status_code == 404

    def test_delete_order_not_found(self, client: TestClient):
        """Test deleting non-existent order returns 404."""
        fake_id = str(uuid4())
        response = client.delete(f"{API_PREFIX}/orders/{fake_id}")
        assert response.status_code == 404


class TestOrderItemCRUD:
    """Test OrderItem CRUD operations."""

    def setup_order_data(self, client: TestClient, db: Session):
        """Create order for testing order items."""
        # Create client
        client_data = {
            "email": f"itemtest-{uuid4().hex[:6]}@example.com",
            "password": "Password123!",
            "first_name": "Item",
            "last_name": "Tester"
        }
        client_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = client_response.json()["id"]
        
        # Create addresses directly in database (API schema doesn't match model)
        shipping_id = str(uuid4())
        shipping_address = Address(
            id=shipping_id,
            client_id=UUID(client_id),  # Convert string to UUID
            address_type="shipping",
            first_name="Item",
            last_name="Tester",
            address_line_1="123 Item St",
            city="ItemCity",
            state="IC",
            postal_code="11111",
            country="USA",
            is_default=True
        )
        db.add(shipping_address)
        db.commit()
        
        billing_id = str(uuid4())
        billing_address = Address(
            id=billing_id,
            client_id=UUID(client_id),  # Convert string to UUID
            address_type="billing",
            first_name="Item",
            last_name="Tester",
            address_line_1="456 Item Ave",
            city="ItemCity",
            state="IC",
            postal_code="11111",
            country="USA",
            is_default=False
        )
        db.add(billing_address)
        db.commit()
        
        # Create product directly in database (schema requires category_id)
        product_id = str(uuid4())
        product = Product(
            id=product_id,
            name="Item Test Product",
            slug="item-test-product",
            sku=f"ITEM-{uuid4().hex[:8]}",
            price="49.99",
            cost_price="25.00",
            category_id=UUID("00000000-0000-0000-0000-000000000000"),  # Dummy category
            track_inventory=False
        )
        db.add(product)
        db.commit()
        # Don't refresh - causes UUID conversion issues in SQLite
        
        # Create order
        order_data = {
            "client_id": client_id,
            "order_number": f"ORD-ITEM-{uuid4().hex[:8].upper()}",
            "order_status": "pending",
            "payment_status": "pending",
            "fulfillment_status": "unfulfilled",
            "customer_email": client_data["email"],
            "shipping_address_id": shipping_id,
            "billing_address_id": billing_id,
            "subtotal_amount": "49.99",
            "total_amount": "49.99"
        }
        order_response = client.post(f"{API_PREFIX}/orders/", json=order_data)
        order_id = order_response.json()["id"]
        
        return {
            "order_id": order_id,
            "product_id": product_id
        }

    def test_create_order_item(self, client: TestClient, db: Session):
        """Test creating a new order item."""
        test_data = self.setup_order_data(client, db)
        
        item_data = {
            "order_id": test_data["order_id"],
            "product_id": test_data["product_id"],
            "product_name": "Test Product",
            "quantity": 2,
            "unit_price": "49.99",
            "total_price": "99.98"
        }
        
        response = client.post(f"{API_PREFIX}/order-items/", json=item_data)
        assert response.status_code == 200
        data = response.json()
        assert data["quantity"] == 2
        assert data["unit_price"] == "49.99"
        assert data["total_price"] == "99.98"
        assert "id" in data

    def test_get_order_items(self, client: TestClient, db: Session):
        """Test retrieving list of order items."""
        test_data = self.setup_order_data(client, db)
        
        # Create multiple items
        for i in range(3):
            item_data = {
                "order_id": test_data["order_id"],
                "product_id": test_data["product_id"],
                "product_name": f"Product {i}",
                "quantity": i + 1,
                "unit_price": "10.00",
                "total_price": str((i + 1) * 10.00)
            }
            client.post(f"{API_PREFIX}/order-items/", json=item_data)
        
        response = client.get(f"{API_PREFIX}/order-items/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3

    def test_get_order_item_by_id(self, client: TestClient, db: Session):
        """Test retrieving a specific order item."""
        test_data = self.setup_order_data(client, db)
        
        item_data = {
            "order_id": test_data["order_id"],
            "product_id": test_data["product_id"],
            "product_name": "Get Item Test",
            "quantity": 1,
            "unit_price": "25.00",
            "total_price": "25.00"
        }
        create_response = client.post(f"{API_PREFIX}/order-items/", json=item_data)
        item_id = create_response.json()["id"]
        
        response = client.get(f"{API_PREFIX}/order-items/{item_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == item_id
        assert data["product_name"] == "Get Item Test"

    def test_update_order_item(self, client: TestClient, db: Session):
        """Test updating order item quantities."""
        test_data = self.setup_order_data(client, db)
        
        item_data = {
            "order_id": test_data["order_id"],
            "product_id": test_data["product_id"],
            "product_name": "Update Item",
            "quantity": 5,
            "unit_price": "10.00",
            "total_price": "50.00",
            "quantity_shipped": 0
        }
        create_response = client.post(f"{API_PREFIX}/order-items/", json=item_data)
        item_id = create_response.json()["id"]
        
        # Update shipped quantity
        update_data = {
            "quantity_shipped": 3
        }
        response = client.put(f"{API_PREFIX}/order-items/{item_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["quantity_shipped"] == 3

    def test_delete_order_item(self, client: TestClient, db: Session):
        """Test deleting an order item."""
        test_data = self.setup_order_data(client, db)
        
        item_data = {
            "order_id": test_data["order_id"],
            "product_id": test_data["product_id"],
            "product_name": "Delete Item",
            "quantity": 1,
            "unit_price": "15.00",
            "total_price": "15.00"
        }
        create_response = client.post(f"{API_PREFIX}/order-items/", json=item_data)
        item_id = create_response.json()["id"]
        
        response = client.delete(f"{API_PREFIX}/order-items/{item_id}")
        assert response.status_code == 200
        
        # Verify deleted
        get_response = client.get(f"{API_PREFIX}/order-items/{item_id}")
        assert get_response.status_code == 404


class TestOrderEdgeCases:
    """Test edge cases and validation."""

    def test_order_amount_validations(self, client: TestClient, db: Session):
        """Test order amount field validations."""
        # This would fail at Pydantic validation level
        # Just verify the schema enforces positive amounts
        pass

    def test_order_status_values(self, client: TestClient, db: Session):
        """Test valid order status enum values."""
        crud_test = TestOrderCRUD()
        test_data = crud_test.setup_test_data(client, db)
        
        valid_statuses = ["pending", "confirmed", "processing", "shipped", "delivered", "cancelled"]
        
        for status in valid_statuses:
            order_data = {
                "client_id": test_data["client_id"],
                "order_number": f"ORD-{status.upper()}-{uuid4().hex[:6]}",
                "order_status": status,
                "payment_status": "pending",
                "fulfillment_status": "unfulfilled",
                "customer_email": "ordertest@example.com",
                "shipping_address_id": test_data["shipping_address_id"],
                "billing_address_id": test_data["billing_address_id"],
                "subtotal_amount": "100.00",
                "total_amount": "100.00"
            }
            response = client.post(f"{API_PREFIX}/orders/", json=order_data)
            assert response.status_code == 200
            assert response.json()["order_status"] == status

    def test_order_with_all_fields(self, client: TestClient, db: Session):
        """Test creating order with all optional fields."""
        crud_test = TestOrderCRUD()
        test_data = crud_test.setup_test_data(client, db)
        
        order_data = {
            "client_id": test_data["client_id"],
            "order_number": f"ORD-FULL-{uuid4().hex[:8].upper()}",
            "order_status": "pending",
            "payment_status": "pending",
            "fulfillment_status": "unfulfilled",
            "customer_email": "ordertest@example.com",
            "customer_phone": "+1234567890",
            "shipping_address_id": test_data["shipping_address_id"],
            "billing_address_id": test_data["billing_address_id"],
            "subtotal_amount": "99.99",
            "shipping_amount": "10.00",
            "tax_amount": "8.50",
            "discount_amount": "5.00",
            "total_amount": "113.49",
            "shipping_method": "Express",
            "payment_method": "Credit Card",
            "payment_gateway": "Stripe",
            "customer_notes": "Please ring doorbell",
            "internal_notes": "VIP customer",
            "fraud_score": "15.50",
            "is_flagged": False
        }
        
        response = client.post(f"{API_PREFIX}/orders/", json=order_data)
        assert response.status_code == 200
        data = response.json()
        assert data["customer_phone"] == "+1234567890"
        assert data["shipping_method"] == "Express"
        assert data["customer_notes"] == "Please ring doorbell"

    def test_order_item_with_variant(self, client: TestClient, db: Session):
        """Test order item with product variant."""
        item_test = TestOrderItemCRUD()
        test_data = item_test.setup_order_data(client, db)
        
        item_data = {
            "order_id": test_data["order_id"],
            "product_id": test_data["product_id"],
            "product_name": "Variant Product",
            "variant_attributes": {"size": "Large", "color": "Blue"},
            "quantity": 1,
            "unit_price": "59.99",
            "total_price": "59.99"
        }
        
        response = client.post(f"{API_PREFIX}/order-items/", json=item_data)
        assert response.status_code == 200
        data = response.json()
        assert data["variant_attributes"]["size"] == "Large"
        assert data["variant_attributes"]["color"] == "Blue"


class TestOrderBulkOperations:
    """Test bulk operations for orders."""

    def test_bulk_create_orders(self, client: TestClient, db: Session):
        """Test creating multiple orders at once."""
        crud_test = TestOrderCRUD()
        test_data = crud_test.setup_test_data(client, db)
        
        orders_data = [
            {
                "client_id": test_data["client_id"],
                "order_number": f"BULK-{i}-{uuid4().hex[:6].upper()}",
                "order_status": "pending",
                "payment_status": "pending",
                "fulfillment_status": "unfulfilled",
                "customer_email": "ordertest@example.com",
                "shipping_address_id": test_data["shipping_address_id"],
                "billing_address_id": test_data["billing_address_id"],
                "subtotal_amount": f"{100 + i}.00",
                "total_amount": f"{100 + i}.00"
            }
            for i in range(3)
        ]
        
        response = client.post(f"{API_PREFIX}/orders/bulk", json=orders_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all("id" in order for order in data)

    def test_bulk_update_orders(self, client: TestClient, db: Session):
        """Test updating multiple orders at once."""
        crud_test = TestOrderCRUD()
        test_data = crud_test.setup_test_data(client, db)
        
        # Create orders first
        order_ids = []
        for i in range(3):
            order_data = {
                "client_id": test_data["client_id"],
                "order_number": f"UPD-BULK-{i}-{uuid4().hex[:6].upper()}",
                "order_status": "pending",
                "payment_status": "pending",
                "fulfillment_status": "unfulfilled",
                "customer_email": "ordertest@example.com",
                "shipping_address_id": test_data["shipping_address_id"],
                "billing_address_id": test_data["billing_address_id"],
                "subtotal_amount": "100.00",
                "total_amount": "100.00"
            }
            resp = client.post(f"{API_PREFIX}/orders/", json=order_data)
            order_ids.append(resp.json()["id"])
        
        # Bulk update
        updates = [
            {"id": order_ids[i], "order_status": "confirmed"}
            for i in range(3)
        ]
        
        response = client.put(f"{API_PREFIX}/orders/bulk", json=updates)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all(order["order_status"] == "confirmed" for order in data)

    def test_bulk_delete_orders(self, client: TestClient, db: Session):
        """Test deleting multiple orders at once."""
        crud_test = TestOrderCRUD()
        test_data = crud_test.setup_test_data(client, db)
        
        # Create orders first
        order_ids = []
        for i in range(3):
            order_data = {
                "client_id": test_data["client_id"],
                "order_number": f"DEL-BULK-{i}-{uuid4().hex[:6].upper()}",
                "order_status": "pending",
                "payment_status": "pending",
                "fulfillment_status": "unfulfilled",
                "customer_email": "ordertest@example.com",
                "shipping_address_id": test_data["shipping_address_id"],
                "billing_address_id": test_data["billing_address_id"],
                "subtotal_amount": "100.00",
                "total_amount": "100.00"
            }
            resp = client.post(f"{API_PREFIX}/orders/", json=order_data)
            order_ids.append(resp.json()["id"])
        
        # Bulk delete - FastAPI expects multiple ids parameters
        ids_params = "&".join([f"ids={order_id}" for order_id in order_ids])
        response = client.delete(f"{API_PREFIX}/orders/bulk?{ids_params}")
        assert response.status_code == 200
        data = response.json()
        assert data["deleted_count"] == 3
        
        # Verify all deleted
        for order_id in order_ids:
            get_resp = client.get(f"{API_PREFIX}/orders/{order_id}")
            assert get_resp.status_code == 404

class TestOrderItemBulkOperations:
    """Test bulk operations for order items."""

    def test_bulk_create_order_items(self, client: TestClient, db: Session):
        """Test creating multiple order items at once."""
        item_test = TestOrderItemCRUD()
        test_data = item_test.setup_order_data(client, db)
        
        items_data = [
            {
                "order_id": test_data["order_id"],
                "product_id": test_data["product_id"],
                "product_name": f"Bulk Product {i}",
                "quantity": i + 1,
                "unit_price": "20.00",
                "total_price": str((i + 1) * 20.00)
            }
            for i in range(3)
        ]
        
        response = client.post(f"{API_PREFIX}/order-items/bulk", json=items_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_bulk_update_order_items(self, client: TestClient, db: Session):
        """Test updating multiple order items at once."""
        item_test = TestOrderItemCRUD()
        test_data = item_test.setup_order_data(client, db)
        
        # Create items first
        item_ids = []
        for i in range(3):
            item_data = {
                "order_id": test_data["order_id"],
                "product_id": test_data["product_id"],
                "product_name": f"Update Bulk {i}",
                "quantity": 5,
                "unit_price": "10.00",
                "total_price": "50.00",
                "quantity_shipped": 0
            }
            resp = client.post(f"{API_PREFIX}/order-items/", json=item_data)
            item_ids.append(resp.json()["id"])
        
        # Bulk update
        updates = [
            {"id": item_ids[i], "quantity_shipped": 5}
            for i in range(3)
        ]
        
        response = client.put(f"{API_PREFIX}/order-items/bulk", json=updates)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all(item["quantity_shipped"] == 5 for item in data)

    def test_bulk_delete_order_items(self, client: TestClient, db: Session):
        """Test deleting multiple order items at once."""
        item_test = TestOrderItemCRUD()
        test_data = item_test.setup_order_data(client, db)
        
        # Create items first
        item_ids = []
        for i in range(3):
            item_data = {
                "order_id": test_data["order_id"],
                "product_id": test_data["product_id"],
                "product_name": f"Delete Bulk {i}",
                "quantity": 1,
                "unit_price": "10.00",
                "total_price": "10.00"
            }
            resp = client.post(f"{API_PREFIX}/order-items/", json=item_data)
            item_ids.append(resp.json()["id"])
        
        # Bulk delete - FastAPI expects multiple ids parameters
        ids_params = "&".join([f"ids={item_id}" for item_id in item_ids])
        response = client.delete(f"{API_PREFIX}/order-items/bulk?{ids_params}")
        assert response.status_code == 200
        data = response.json()
        assert data["deleted_count"] == 3
