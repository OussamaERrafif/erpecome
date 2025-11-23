import pytest
from uuid import uuid4, UUID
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


class TestShippingCarrierCRUD:
    """Test CRUD operations for Shipping Carriers"""

    def test_create_shipping_carrier(self):
        response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "UPS",
                "carrier_name": "United Parcel Service",
                "carrier_type": "parcel",
                "website": "https://www.ups.com",
                "customer_service_phone": "1-800-742-5877",
                "is_active": True,
                "supports_tracking": True,
                "supports_insurance": True,
                "integration_type": "api"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["carrier_code"] == "UPS"
        assert data["carrier_name"] == "United Parcel Service"
        assert data["carrier_type"] == "parcel"
        assert data["integration_type"] == "api"
        assert "id" in data
        assert "created_at" in data

    def test_create_carrier_duplicate_code(self):
        # Create first carrier
        client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "FEDEX",
                "carrier_name": "FedEx Corporation",
                "carrier_type": "parcel"
            }
        )
        # Try to create duplicate
        response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "FEDEX",
                "carrier_name": "FedEx Copy",
                "carrier_type": "freight"
            }
        )
        assert response.status_code == 400

    def test_get_shipping_carriers(self):
        # Create multiple carriers
        carriers = [
            {"carrier_code": "UPS", "carrier_name": "UPS", "carrier_type": "parcel"},
            {"carrier_code": "FEDEX", "carrier_name": "FedEx", "carrier_type": "parcel"},
            {"carrier_code": "USPS", "carrier_name": "USPS", "carrier_type": "parcel"}
        ]
        for carrier_data in carriers:
            client.post("/api/v1/shipping-carriers/", json=carrier_data)
        
        response = client.get("/api/v1/shipping-carriers/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_get_shipping_carrier_by_id(self):
        create_response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "DHL",
                "carrier_name": "DHL Express",
                "carrier_type": "parcel"
            }
        )
        carrier_id = create_response.json()["id"]
        
        response = client.get(f"/api/v1/shipping-carriers/{carrier_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == carrier_id
        assert data["carrier_code"] == "DHL"

    def test_update_shipping_carrier(self):
        create_response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "AMAZON",
                "carrier_name": "Amazon Logistics",
                "carrier_type": "parcel",
                "is_active": True
            }
        )
        carrier_id = create_response.json()["id"]
        
        response = client.put(
            f"/api/v1/shipping-carriers/{carrier_id}",
            json={
                "carrier_name": "Amazon Shipping",
                "is_active": False
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["carrier_name"] == "Amazon Shipping"
        assert data["is_active"] == False
        assert data["carrier_code"] == "AMAZON"  # Should not change

    def test_delete_shipping_carrier(self):
        create_response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "ONTRAC",
                "carrier_name": "OnTrac",
                "carrier_type": "parcel"
            }
        )
        carrier_id = create_response.json()["id"]
        
        response = client.delete(f"/api/v1/shipping-carriers/{carrier_id}")
        assert response.status_code == 200
        
        # Verify deletion
        get_response = client.get(f"/api/v1/shipping-carriers/{carrier_id}")
        assert get_response.status_code == 404

    def test_get_nonexistent_carrier(self):
        fake_id = str(uuid4())
        response = client.get(f"/api/v1/shipping-carriers/{fake_id}")
        assert response.status_code == 404


class TestShippingServiceCRUD:
    """Test CRUD operations for Shipping Services"""

    @pytest.fixture
    def carrier(self):
        """Create a carrier for service tests"""
        response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "UPS",
                "carrier_name": "United Parcel Service",
                "carrier_type": "parcel"
            }
        )
        return response.json()

    def test_create_shipping_service(self, carrier):
        response = client.post(
            "/api/v1/shipping-services/",
            json={
                "carrier_id": carrier["id"],
                "service_code": "UPS_GROUND",
                "service_name": "UPS Ground",
                "service_description": "Standard ground delivery",
                "estimated_days_min": 1,
                "estimated_days_max": 5,
                "is_expedited": False,
                "is_international": False,
                "max_weight_kg": "68.00",
                "requires_signature": False,
                "is_active": True
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["service_code"] == "UPS_GROUND"
        assert data["service_name"] == "UPS Ground"
        assert data["carrier_id"] == carrier["id"]
        assert data["estimated_days_min"] == 1
        assert data["estimated_days_max"] == 5
        assert "id" in data

    def test_create_expedited_service(self, carrier):
        response = client.post(
            "/api/v1/shipping-services/",
            json={
                "carrier_id": carrier["id"],
                "service_code": "UPS_NEXT_DAY",
                "service_name": "UPS Next Day Air",
                "estimated_days_min": 1,
                "estimated_days_max": 1,
                "is_expedited": True,
                "is_international": False,
                "requires_signature": True
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_expedited"] == True
        assert data["requires_signature"] == True

    def test_create_international_service(self, carrier):
        response = client.post(
            "/api/v1/shipping-services/",
            json={
                "carrier_id": carrier["id"],
                "service_code": "UPS_WORLDWIDE",
                "service_name": "UPS Worldwide Express",
                "estimated_days_min": 2,
                "estimated_days_max": 5,
                "is_international": True
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_international"] == True

    def test_get_shipping_services(self, carrier):
        # Create multiple services
        services = [
            {
                "carrier_id": carrier["id"],
                "service_code": "UPS_GROUND",
                "service_name": "UPS Ground",
                "estimated_days_min": 1,
                "estimated_days_max": 5
            },
            {
                "carrier_id": carrier["id"],
                "service_code": "UPS_2DAY",
                "service_name": "UPS 2nd Day Air",
                "estimated_days_min": 2,
                "estimated_days_max": 2
            }
        ]
        for service_data in services:
            client.post("/api/v1/shipping-services/", json=service_data)
        
        response = client.get("/api/v1/shipping-services/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2

    def test_get_shipping_service_by_id(self, carrier):
        create_response = client.post(
            "/api/v1/shipping-services/",
            json={
                "carrier_id": carrier["id"],
                "service_code": "UPS_3DAY",
                "service_name": "UPS 3 Day Select",
                "estimated_days_min": 3,
                "estimated_days_max": 3
            }
        )
        service_id = create_response.json()["id"]
        
        response = client.get(f"/api/v1/shipping-services/{service_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == service_id
        assert data["service_code"] == "UPS_3DAY"

    def test_update_shipping_service(self, carrier):
        create_response = client.post(
            "/api/v1/shipping-services/",
            json={
                "carrier_id": carrier["id"],
                "service_code": "UPS_SAVER",
                "service_name": "UPS Saver",
                "estimated_days_min": 1,
                "estimated_days_max": 3,
                "is_active": True
            }
        )
        service_id = create_response.json()["id"]
        
        response = client.put(
            f"/api/v1/shipping-services/{service_id}",
            json={
                "service_name": "UPS Worldwide Saver",
                "estimated_days_min": 2,
                "is_active": False
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["service_name"] == "UPS Worldwide Saver"
        assert data["estimated_days_min"] == 2
        assert data["is_active"] == False

    def test_delete_shipping_service(self, carrier):
        create_response = client.post(
            "/api/v1/shipping-services/",
            json={
                "carrier_id": carrier["id"],
                "service_code": "UPS_FREIGHT",
                "service_name": "UPS Freight"
            }
        )
        service_id = create_response.json()["id"]
        
        response = client.delete(f"/api/v1/shipping-services/{service_id}")
        assert response.status_code == 200
        
        # Verify deletion
        get_response = client.get(f"/api/v1/shipping-services/{service_id}")
        assert get_response.status_code == 404


class TestShippingEdgeCases:
    """Test edge cases and validation"""

    def test_create_carrier_with_api_credentials(self):
        response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "SHIPPO",
                "carrier_name": "Shippo API",
                "carrier_type": "parcel",  # Changed from third_party
                "integration_type": "api",
                "api_credentials": {
                    "api_key": "test_key_123",
                    "secret": "test_secret_456"
                }
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["api_credentials"] is not None
        assert "api_key" in data["api_credentials"]

    def test_create_carrier_freight_type(self):
        response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "REDDAWAY",
                "carrier_name": "Reddaway Freight",
                "carrier_type": "freight"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["carrier_type"] == "freight"

    def test_create_service_with_weight_constraints(self):
        carrier_response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "USPS",
                "carrier_name": "USPS",
                "carrier_type": "parcel"
            }
        )
        carrier_id = carrier_response.json()["id"]
        
        response = client.post(
            "/api/v1/shipping-services/",
            json={
                "carrier_id": carrier_id,
                "service_code": "USPS_PRIORITY",
                "service_name": "USPS Priority Mail",
                "max_weight_kg": "31.75",
                "max_length_cm": "108.00",
                "max_width_cm": "108.00",
                "max_height_cm": "108.00"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert float(data["max_weight_kg"]) == 31.75

    def test_inactive_carrier(self):
        response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "LEGACY",
                "carrier_name": "Legacy Carrier",
                "carrier_type": "parcel",
                "is_active": False
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] == False

    def test_update_nonexistent_carrier(self):
        fake_id = str(uuid4())
        response = client.put(
            f"/api/v1/shipping-carriers/{fake_id}",
            json={"carrier_name": "Updated Name"}
        )
        assert response.status_code == 404

    def test_delete_nonexistent_service(self):
        fake_id = str(uuid4())
        response = client.delete(f"/api/v1/shipping-services/{fake_id}")
        assert response.status_code == 404


class TestShippingBulkOperations:
    """Test bulk operations for Shipping Carriers and Services"""

    def test_bulk_create_carriers(self):
        carriers_data = [
            {"carrier_code": "UPS", "carrier_name": "UPS", "carrier_type": "parcel"},
            {"carrier_code": "FEDEX", "carrier_name": "FedEx", "carrier_type": "parcel"},
            {"carrier_code": "DHL", "carrier_name": "DHL", "carrier_type": "parcel"}
        ]
        
        response = client.post("/api/v1/shipping-carriers/bulk", json=carriers_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all("id" in carrier for carrier in data)

    def test_bulk_update_carriers(self):
        # Create carriers first
        create_response = client.post(
            "/api/v1/shipping-carriers/bulk",
            json=[
                {"carrier_code": "C1", "carrier_name": "Carrier 1", "carrier_type": "parcel"},
                {"carrier_code": "C2", "carrier_name": "Carrier 2", "carrier_type": "freight"}
            ]
        )
        carriers = create_response.json()
        
        # Update them
        updates = [
            {"id": carriers[0]["id"], "carrier_name": "Updated Carrier 1", "is_active": False},
            {"id": carriers[1]["id"], "carrier_name": "Updated Carrier 2", "is_active": False}
        ]
        
        response = client.put("/api/v1/shipping-carriers/bulk", json=updates)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["carrier_name"] == "Updated Carrier 1"
        assert data[0]["is_active"] == False

    def test_bulk_delete_carriers(self):
        # Create carriers
        create_response = client.post(
            "/api/v1/shipping-carriers/bulk",
            json=[
                {"carrier_code": "DEL1", "carrier_name": "Delete 1", "carrier_type": "parcel"},
                {"carrier_code": "DEL2", "carrier_name": "Delete 2", "carrier_type": "parcel"}
            ]
        )
        carriers = create_response.json()
        carrier_ids = [carrier["id"] for carrier in carriers]
        
        response = client.delete(
            f"/api/v1/shipping-carriers/bulk?ids={carrier_ids[0]}&ids={carrier_ids[1]}"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["deleted_count"] == 2

    def test_bulk_create_services(self):
        # Create carrier first
        carrier_response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "BULK_TEST",
                "carrier_name": "Bulk Test Carrier",
                "carrier_type": "parcel"
            }
        )
        carrier_id = carrier_response.json()["id"]
        
        services_data = [
            {
                "carrier_id": carrier_id,
                "service_code": "SERVICE1",
                "service_name": "Service 1",
                "estimated_days_min": 1,
                "estimated_days_max": 3
            },
            {
                "carrier_id": carrier_id,
                "service_code": "SERVICE2",
                "service_name": "Service 2",
                "estimated_days_min": 2,
                "estimated_days_max": 5
            }
        ]
        
        response = client.post("/api/v1/shipping-services/bulk", json=services_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert all("id" in service for service in data)

    def test_bulk_update_services(self):
        # Create carrier and services
        carrier_response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "UPDATE_TEST",
                "carrier_name": "Update Test Carrier",
                "carrier_type": "parcel"
            }
        )
        carrier_id = carrier_response.json()["id"]
        
        create_response = client.post(
            "/api/v1/shipping-services/bulk",
            json=[
                {
                    "carrier_id": carrier_id,
                    "service_code": "S1",
                    "service_name": "Service 1",
                    "is_active": True
                },
                {
                    "carrier_id": carrier_id,
                    "service_code": "S2",
                    "service_name": "Service 2",
                    "is_active": True
                }
            ]
        )
        services = create_response.json()
        
        # Update them
        updates = [
            {"id": services[0]["id"], "service_name": "Updated Service 1", "is_active": False},
            {"id": services[1]["id"], "service_name": "Updated Service 2", "is_active": False}
        ]
        
        response = client.put("/api/v1/shipping-services/bulk", json=updates)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["service_name"] == "Updated Service 1"
        assert data[0]["is_active"] == False

    def test_bulk_delete_services(self):
        # Create carrier and services
        carrier_response = client.post(
            "/api/v1/shipping-carriers/",
            json={
                "carrier_code": "DELETE_TEST",
                "carrier_name": "Delete Test Carrier",
                "carrier_type": "parcel"
            }
        )
        carrier_id = carrier_response.json()["id"]
        
        create_response = client.post(
            "/api/v1/shipping-services/bulk",
            json=[
                {
                    "carrier_id": carrier_id,
                    "service_code": "D1",
                    "service_name": "Delete 1"
                },
                {
                    "carrier_id": carrier_id,
                    "service_code": "D2",
                    "service_name": "Delete 2"
                }
            ]
        )
        services = create_response.json()
        service_ids = [service["id"] for service in services]
        
        response = client.delete(
            f"/api/v1/shipping-services/bulk?ids={service_ids[0]}&ids={service_ids[1]}"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["deleted_count"] == 2
