import pytest
from uuid import uuid4, UUID
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from decimal import Decimal

from main import app
from database import get_db
from models.base import Base


# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def shipping_carrier():
    """Create a shipping carrier for tests"""
    response = client.post(
        "/api/v1/shipping-carriers/",
        json={
            "carrier_code": "UPS_TEST",
            "carrier_name": "UPS Test Carrier",
            "carrier_type": "parcel",
            "is_active": True
        }
    )
    return response.json()["id"]


@pytest.fixture
def shipping_service(shipping_carrier):
    """Create a shipping service for tests"""
    response = client.post(
        "/api/v1/shipping-services/",
        json={
            "carrier_id": shipping_carrier,
            "service_code": "GROUND",
            "service_name": "Ground Shipping",
            "estimated_days_min": 3,
            "estimated_days_max": 5,
            "max_weight_kg": 30.0,
            "is_active": True
        }
    )
    return response.json()["id"]


@pytest.fixture
def order_fulfillment_route():
    """Create order route via simplified direct database creation"""
    from models.orders import OrderFulfillmentRoute
    from database import SessionLocal
    
    db = SessionLocal()
    
    try:
        # Just create a minimal route for testing shipments - let default generate ID
        # Use actual UUID objects for foreign keys since model expects UUID type
        route = OrderFulfillmentRoute(
            order_id=uuid4(),  # Mock order ID as UUID object
            fulfillment_center_id=uuid4(),  # Mock FC ID as UUID object
            shipping_rate_id=uuid4(),  # Mock shipping rate ID
            route_status="pending"
        )
        db.add(route)
        db.commit()
        db.refresh(route)
        
        route_id = str(route.id)
        db.close()
        
        return route_id
    except Exception as e:
        db.rollback()
        db.close()
        raise e


@pytest.fixture
def carrier():
    """Create a shipping carrier for tests"""
    response = client.post(
        "/api/v1/shipping-carriers/",
        json={
            "carrier_code": "TEST_CARRIER",
            "carrier_name": "Test Carrier",
            "carrier_type": "parcel"
        }
    )
    return response.json()


@pytest.fixture
def shipping_service(carrier):
    """Create a shipping service for tests"""
    response = client.post(
        "/api/v1/shipping-services/",
        json={
            "carrier_id": carrier["id"],
            "service_code": "TEST_SERVICE",
            "service_name": "Test Service",
            "estimated_days_min": 1,
            "estimated_days_max": 3
        }
    )
    return response.json()


class TestShipmentCRUD:
    """Test CRUD operations for Shipments"""

    def test_create_shipment(self, order_fulfillment_route, carrier, shipping_service):
        response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"],
                "tracking_number": "1Z999AA10123456784",
                "package_weight_kg": "2.5",
                "package_length_cm": "30.0",
                "package_width_cm": "20.0",
                "package_height_cm": "15.0",
                "packaging_type": "box",
                "shipment_status": "label_created"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["shipment_number"].startswith("SHIP_")
        assert data["carrier_id"] == carrier["id"]
        assert data["service_id"] == shipping_service["id"]
        assert data["tracking_number"] == "1Z999AA10123456784"
        assert data["shipment_status"] == "label_created"
        assert "id" in data
        assert "created_at" in data

    def test_create_shipment_duplicate_number(self, order_fulfillment_route, carrier, shipping_service):
        shipment_number = f"SHIP_{uuid4().hex[:12]}"
        # Create first shipment
        client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": shipment_number,
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"]
            }
        )
        # Try to create duplicate
        response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": shipment_number,
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"]
            }
        )
        assert response.status_code == 400

    def test_get_shipments(self, order_fulfillment_route, carrier, shipping_service):
        # Create multiple shipments
        for i in range(3):
            client.post(
                "/api/v1/shipments/",
                json={
                    "route_id": order_fulfillment_route,
                    "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                    "carrier_id": carrier["id"],
                    "service_id": shipping_service["id"]
                }
            )
        
        response = client.get("/api/v1/shipments/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3

    def test_get_shipment_by_id(self, order_fulfillment_route, carrier, shipping_service):
        create_response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"],
                "tracking_number": "TRK123456"
            }
        )
        shipment_id = create_response.json()["id"]
        
        response = client.get(f"/api/v1/shipments/{shipment_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == shipment_id
        assert data["tracking_number"] == "TRK123456"

    def test_update_shipment(self, order_fulfillment_route, carrier, shipping_service):
        create_response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"],
                "shipment_status": "label_created"
            }
        )
        shipment_id = create_response.json()["id"]
        
        response = client.put(
            f"/api/v1/shipments/{shipment_id}",
            json={
                "shipment_status": "in_transit",
                "tracking_number": "NEW_TRACKING_123"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["shipment_status"] == "in_transit"
        assert data["tracking_number"] == "NEW_TRACKING_123"

    def test_delete_shipment(self, order_fulfillment_route, carrier, shipping_service):
        create_response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"]
            }
        )
        shipment_id = create_response.json()["id"]
        
        response = client.delete(f"/api/v1/shipments/{shipment_id}")
        assert response.status_code == 200
        
        # Verify deletion
        get_response = client.get(f"/api/v1/shipments/{shipment_id}")
        assert get_response.status_code == 404

    def test_get_nonexistent_shipment(self):
        fake_id = str(uuid4())
        response = client.get(f"/api/v1/shipments/{fake_id}")
        assert response.status_code == 404


class TestShipmentStatusFlow:
    """Test shipment status transitions"""

    def test_shipment_lifecycle(self, order_fulfillment_route, carrier, shipping_service):
        # Create shipment
        create_response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"],
                "shipment_status": "label_created"
            }
        )
        shipment_id = create_response.json()["id"]
        
        # Update to picked_up
        response = client.put(
            f"/api/v1/shipments/{shipment_id}",
            json={"shipment_status": "picked_up"}
        )
        assert response.status_code == 200
        assert response.json()["shipment_status"] == "picked_up"
        
        # Update to in_transit
        response = client.put(
            f"/api/v1/shipments/{shipment_id}",
            json={"shipment_status": "in_transit"}
        )
        assert response.status_code == 200
        assert response.json()["shipment_status"] == "in_transit"
        
        # Update to out_for_delivery
        response = client.put(
            f"/api/v1/shipments/{shipment_id}",
            json={"shipment_status": "out_for_delivery"}
        )
        assert response.status_code == 200
        assert response.json()["shipment_status"] == "out_for_delivery"
        
        # Update to delivered
        response = client.put(
            f"/api/v1/shipments/{shipment_id}",
            json={"shipment_status": "delivered"}
        )
        assert response.status_code == 200
        assert response.json()["shipment_status"] == "delivered"

    def test_shipment_exception_status(self, order_fulfillment_route, carrier, shipping_service):
        create_response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"],
                "shipment_status": "in_transit"
            }
        )
        shipment_id = create_response.json()["id"]
        
        # Update to exception
        response = client.put(
            f"/api/v1/shipments/{shipment_id}",
            json={"shipment_status": "exception"}
        )
        assert response.status_code == 200
        assert response.json()["shipment_status"] == "exception"


class TestShipmentEdgeCases:
    """Test edge cases and special scenarios"""

    def test_create_international_shipment(self, order_fulfillment_route, carrier, shipping_service):
        response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"INTL_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"],
                "customs_value": "250.00",
                "customs_description": "Electronics",
                "hs_code": "8517.12.0000"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert float(data["customs_value"]) == 250.0
        assert data["customs_description"] == "Electronics"
        assert data["hs_code"] == "8517.12.0000"

    def test_create_shipment_with_label(self, order_fulfillment_route, carrier, shipping_service):
        response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"],
                "label_url": "https://example.com/labels/12345.pdf",
                "commercial_invoice_url": "https://example.com/invoices/12345.pdf"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "labels/12345.pdf" in data["label_url"]
        assert "invoices/12345.pdf" in data["commercial_invoice_url"]

    def test_create_shipment_with_dimensions(self, order_fulfillment_route, carrier, shipping_service):
        response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"],
                "package_weight_kg": "15.5",
                "package_length_cm": "50.0",
                "package_width_cm": "40.0",
                "package_height_cm": "30.0",
                "packaging_type": "pallet"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert float(data["package_weight_kg"]) == 15.5
        assert float(data["package_length_cm"]) == 50.0
        assert data["packaging_type"] == "pallet"

    def test_update_shipment_weight(self, order_fulfillment_route, carrier, shipping_service):
        create_response = client.post(
            "/api/v1/shipments/",
            json={
                "route_id": order_fulfillment_route,
                "shipment_number": f"SHIP_{uuid4().hex[:12]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"],
                "package_weight_kg": "5.0"
            }
        )
        shipment_id = create_response.json()["id"]
        
        response = client.put(
            f"/api/v1/shipments/{shipment_id}",
            json={"package_weight_kg": "6.5"}
        )
        assert response.status_code == 200
        data = response.json()
        assert float(data["package_weight_kg"]) == 6.5

    def test_update_nonexistent_shipment(self):
        fake_id = str(uuid4())
        response = client.put(
            f"/api/v1/shipments/{fake_id}",
            json={"shipment_status": "delivered"}
        )
        assert response.status_code == 404

    def test_delete_nonexistent_shipment(self):
        fake_id = str(uuid4())
        response = client.delete(f"/api/v1/shipments/{fake_id}")
        assert response.status_code == 404


class TestShipmentBulkOperations:
    """Test bulk operations for Shipments"""

    def test_bulk_create_shipments(self, order_fulfillment_route, carrier, shipping_service):
        shipments_data = [
            {
                "route_id": order_fulfillment_route,
                "shipment_number": f"BULK1_{uuid4().hex[:8]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"]
            },
            {
                "route_id": order_fulfillment_route,
                "shipment_number": f"BULK2_{uuid4().hex[:8]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"]
            },
            {
                "route_id": order_fulfillment_route,
                "shipment_number": f"BULK3_{uuid4().hex[:8]}",
                "carrier_id": carrier["id"],
                "service_id": shipping_service["id"]
            }
        ]
        
        response = client.post("/api/v1/shipments/bulk", json=shipments_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all("id" in shipment for shipment in data)
        assert all(shipment["carrier_id"] == carrier["id"] for shipment in data)

    def test_bulk_update_shipments(self, order_fulfillment_route, carrier, shipping_service):
        # Create shipments first
        create_response = client.post(
            "/api/v1/shipments/bulk",
            json=[
                {
                    "route_id": order_fulfillment_route,
                    "shipment_number": f"UP1_{uuid4().hex[:8]}",
                    "carrier_id": carrier["id"],
                    "service_id": shipping_service["id"],
                    "shipment_status": "label_created"
                },
                {
                    "route_id": order_fulfillment_route,
                    "shipment_number": f"UP2_{uuid4().hex[:8]}",
                    "carrier_id": carrier["id"],
                    "service_id": shipping_service["id"],
                    "shipment_status": "label_created"
                }
            ]
        )
        shipments = create_response.json()
        
        # Update them
        updates = [
            {
                "id": shipments[0]["id"],
                "shipment_status": "in_transit",
                "tracking_number": "TRK001"
            },
            {
                "id": shipments[1]["id"],
                "shipment_status": "in_transit",
                "tracking_number": "TRK002"
            }
        ]
        
        response = client.put("/api/v1/shipments/bulk", json=updates)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["shipment_status"] == "in_transit"
        assert data[0]["tracking_number"] == "TRK001"
        assert data[1]["shipment_status"] == "in_transit"
        assert data[1]["tracking_number"] == "TRK002"

    def test_bulk_delete_shipments(self, order_fulfillment_route, carrier, shipping_service):
        # Create shipments
        create_response = client.post(
            "/api/v1/shipments/bulk",
            json=[
                {
                    "route_id": order_fulfillment_route,
                    "shipment_number": f"DEL1_{uuid4().hex[:8]}",
                    "carrier_id": carrier["id"],
                    "service_id": shipping_service["id"]
                },
                {
                    "route_id": order_fulfillment_route,
                    "shipment_number": f"DEL2_{uuid4().hex[:8]}",
                    "carrier_id": carrier["id"],
                    "service_id": shipping_service["id"]
                }
            ]
        )
        shipments = create_response.json()
        shipment_ids = [shipment["id"] for shipment in shipments]
        
        response = client.delete(
            f"/api/v1/shipments/bulk?ids={shipment_ids[0]}&ids={shipment_ids[1]}"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["deleted_count"] == 2
        
        # Verify deletions
        for shipment_id in shipment_ids:
            get_response = client.get(f"/api/v1/shipments/{shipment_id}")
            assert get_response.status_code == 404

    def test_bulk_update_to_delivered(self, order_fulfillment_route, carrier, shipping_service):
        # Create multiple shipments
        create_response = client.post(
            "/api/v1/shipments/bulk",
            json=[
                {
                    "route_id": order_fulfillment_route,
                    "shipment_number": f"DELV1_{uuid4().hex[:8]}",
                    "carrier_id": carrier["id"],
                    "service_id": shipping_service["id"],
                    "shipment_status": "out_for_delivery"
                },
                {
                    "route_id": order_fulfillment_route,
                    "shipment_number": f"DELV2_{uuid4().hex[:8]}",
                    "carrier_id": carrier["id"],
                    "service_id": shipping_service["id"],
                    "shipment_status": "out_for_delivery"
                }
            ]
        )
        shipments = create_response.json()
        
        # Mark all as delivered
        updates = [
            {"id": shipment["id"], "shipment_status": "delivered"}
            for shipment in shipments
        ]
        
        response = client.put("/api/v1/shipments/bulk", json=updates)
        assert response.status_code == 200
        data = response.json()
        assert all(shipment["shipment_status"] == "delivered" for shipment in data)
