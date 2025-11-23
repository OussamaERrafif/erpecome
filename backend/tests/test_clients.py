"""
Comprehensive test suite for Client module.
Tests all CRUD operations, authentication, and client management features.
"""
import pytest
from datetime import datetime, date, timedelta
from uuid import uuid4
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

# API prefix for all client endpoints
API_PREFIX = "/api/v1"


class TestClientCRUD:
    """Test basic Client CRUD operations."""

    def test_create_client(self, client: TestClient, db: Session):
        """Test creating a new client."""
        client_data = {
            "email": "newclient@example.com",
            "password": "SecurePass123!",
            "first_name": "John",
            "last_name": "Doe",
            "phone": "+1234567890"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == client_data["email"]
        assert data["first_name"] == client_data["first_name"]
        assert data["last_name"] == client_data["last_name"]
        assert data["phone"] == client_data["phone"]
        assert "password" not in data
        assert "password_hash" not in data
        assert "id" in data
        assert data["is_active"] == True
        assert data["is_verified"] == False

    def test_create_client_duplicate_email(self, client: TestClient, db: Session):
        """Test creating client with duplicate email fails."""
        client_data = {
            "email": "duplicate@example.com",
            "password": "Password123!",
            "first_name": "First",
            "last_name": "User"
        }
        # Create first client
        response1 = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response1.status_code == 201
        
        # Try to create duplicate
        response2 = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response2.status_code == 400
        assert "already registered" in response2.json()["detail"].lower()

    def test_create_client_invalid_email(self, client: TestClient):
        """Test creating client with invalid email fails."""
        client_data = {
            "email": "not-an-email",
            "password": "Password123!",
            "first_name": "Test",
            "last_name": "User"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 422

    def test_create_client_short_password(self, client: TestClient):
        """Test creating client with short password fails."""
        client_data = {
            "email": "test@example.com",
            "password": "short",
            "first_name": "Test",
            "last_name": "User"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 422

    def test_create_client_with_optional_fields(self, client: TestClient):
        """Test creating client with all optional fields."""
        client_data = {
            "email": "complete@example.com",
            "password": "Password123!",
            "first_name": "Jane",
            "last_name": "Smith",
            "phone": "+9876543210",
            "date_of_birth": "1990-05-15",
            "gender": "female",
            "newsletter_subscribed": True,
            "marketing_consent": True
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 201
        data = response.json()
        assert data["newsletter_subscribed"] == True
        assert data["marketing_consent"] == True

    def test_get_clients(self, client: TestClient, db: Session):
        """Test retrieving list of clients."""
        # Create multiple clients
        for i in range(3):
            client_data = {
                "email": f"client{i}@example.com",
                "password": "Password123!",
                "first_name": f"Client{i}",
                "last_name": "Test"
            }
            client.post(f"{API_PREFIX}/clients", json=client_data)
        
        response = client.get(f"{API_PREFIX}/clients")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3

    def test_get_clients_with_pagination(self, client: TestClient, db: Session):
        """Test client list pagination."""
        # Create clients
        for i in range(5):
            client_data = {
                "email": f"page{i}@example.com",
                "password": "Password123!",
                "first_name": f"Page{i}",
                "last_name": "Test"
            }
            client.post(f"{API_PREFIX}/clients", json=client_data)
        
        response = client.get(f"{API_PREFIX}/clients?skip=0&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 2

    def test_get_clients_with_filters(self, client: TestClient, db: Session):
        """Test filtering clients by status."""
        # Create clients
        client_data = {
            "email": "active@example.com",
            "password": "Password123!",
            "first_name": "Active",
            "last_name": "Client"
        }
        client.post(f"{API_PREFIX}/clients", json=client_data)
        
        response = client.get(f"{API_PREFIX}/clients?is_active=true")
        assert response.status_code == 200
        data = response.json()
        assert all(c["is_active"] for c in data)

    def test_get_clients_with_search(self, client: TestClient, db: Session):
        """Test searching clients."""
        client_data = {
            "email": "searchable@example.com",
            "password": "Password123!",
            "first_name": "Searchable",
            "last_name": "Client"
        }
        client.post(f"{API_PREFIX}/clients", json=client_data)
        
        response = client.get(f"{API_PREFIX}/clients?search=searchable")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any("searchable" in c["email"].lower() for c in data)

    def test_get_client_by_id(self, client: TestClient, db: Session):
        """Test retrieving a specific client by ID."""
        # Create client
        client_data = {
            "email": "getme@example.com",
            "password": "Password123!",
            "first_name": "Get",
            "last_name": "Me"
        }
        create_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = create_response.json()["id"]
        
        response = client.get(f"{API_PREFIX}/clients/{client_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == client_id
        assert data["email"] == client_data["email"]

    def test_get_client_not_found(self, client: TestClient):
        """Test retrieving non-existent client returns 404."""
        fake_id = str(uuid4())
        response = client.get(f"{API_PREFIX}/clients/{fake_id}")
        assert response.status_code == 404

    def test_update_client(self, client: TestClient, db: Session):
        """Test updating client information."""
        # Create client
        client_data = {
            "email": "updateme@example.com",
            "password": "Password123!",
            "first_name": "Old",
            "last_name": "Name"
        }
        create_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = create_response.json()["id"]
        
        # Update client
        update_data = {
            "first_name": "New",
            "last_name": "Updated",
            "phone": "+1111111111"
        }
        response = client.put(f"{API_PREFIX}/clients/{client_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "New"
        assert data["last_name"] == "Updated"
        assert data["phone"] == "+1111111111"

    def test_update_client_partial(self, client: TestClient, db: Session):
        """Test partial update of client."""
        # Create client
        client_data = {
            "email": "partial@example.com",
            "password": "Password123!",
            "first_name": "Partial",
            "last_name": "Update",
            "phone": "+2222222222"
        }
        create_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = create_response.json()["id"]
        
        # Update only first name
        update_data = {"first_name": "OnlyFirst"}
        response = client.put(f"{API_PREFIX}/clients/{client_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "OnlyFirst"
        assert data["last_name"] == "Update"  # Should remain unchanged
        assert data["phone"] == "+2222222222"  # Should remain unchanged

    def test_update_client_not_found(self, client: TestClient):
        """Test updating non-existent client returns 404."""
        fake_id = str(uuid4())
        update_data = {"first_name": "New"}
        response = client.put(f"{API_PREFIX}/clients/{fake_id}", json=update_data)
        assert response.status_code == 404

    def test_delete_client(self, client: TestClient, db: Session):
        """Test deleting a client (soft delete)."""
        # Create client
        client_data = {
            "email": "deleteme@example.com",
            "password": "Password123!",
            "first_name": "Delete",
            "last_name": "Me"
        }
        create_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = create_response.json()["id"]
        
        # Delete client
        response = client.delete(f"{API_PREFIX}/clients/{client_id}")
        assert response.status_code == 204
        
        # Verify client is not found after deletion
        get_response = client.get(f"{API_PREFIX}/clients/{client_id}")
        assert get_response.status_code == 404

    def test_delete_client_not_found(self, client: TestClient):
        """Test deleting non-existent client returns 404."""
        fake_id = str(uuid4())
        response = client.delete(f"{API_PREFIX}/clients/{fake_id}")
        assert response.status_code == 404


class TestClientAuthentication:
    """Test client authentication and login features."""

    def test_client_login_success(self, client: TestClient, db: Session):
        """Test successful client login."""
        # Create client
        client_data = {
            "email": "logintest@example.com",
            "password": "Password123!",
            "first_name": "Login",
            "last_name": "Test"
        }
        client.post(f"{API_PREFIX}/clients", json=client_data)
        
        # Login
        login_data = {
            "email": "logintest@example.com",
            "password": "Password123!"
        }
        response = client.post(f"{API_PREFIX}/clients/login", json=login_data)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == login_data["email"]

    def test_client_login_wrong_password(self, client: TestClient, db: Session):
        """Test login with wrong password fails."""
        # Create client
        client_data = {
            "email": "wrongpass@example.com",
            "password": "CorrectPassword123!",
            "first_name": "Wrong",
            "last_name": "Pass"
        }
        client.post(f"{API_PREFIX}/clients", json=client_data)
        
        # Try login with wrong password
        login_data = {
            "email": "wrongpass@example.com",
            "password": "WrongPassword123!"
        }
        response = client.post(f"{API_PREFIX}/clients/login", json=login_data)
        assert response.status_code == 401
        assert "invalid credentials" in response.json()["detail"].lower()

    def test_client_login_nonexistent_email(self, client: TestClient):
        """Test login with non-existent email fails."""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "Password123!"
        }
        response = client.post(f"{API_PREFIX}/clients/login", json=login_data)
        assert response.status_code == 401


class TestClientPasswordManagement:
    """Test client password change and reset features."""

    def test_change_password_success(self, client: TestClient, db: Session):
        """Test successful password change."""
        # Create client
        client_data = {
            "email": "changepass@example.com",
            "password": "OldPassword123!",
            "first_name": "Change",
            "last_name": "Pass"
        }
        create_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = create_response.json()["id"]
        
        # Change password
        password_data = {
            "old_password": "OldPassword123!",
            "new_password": "NewPassword456!"
        }
        response = client.post(
            f"{API_PREFIX}/clients/{client_id}/change-password",
            json=password_data
        )
        assert response.status_code == 200
        
        # Verify can login with new password
        login_data = {
            "email": "changepass@example.com",
            "password": "NewPassword456!"
        }
        login_response = client.post(f"{API_PREFIX}/clients/login", json=login_data)
        assert login_response.status_code == 200

    def test_change_password_wrong_old_password(self, client: TestClient, db: Session):
        """Test password change with wrong old password fails."""
        # Create client
        client_data = {
            "email": "wrongold@example.com",
            "password": "CorrectOld123!",
            "first_name": "Wrong",
            "last_name": "Old"
        }
        create_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = create_response.json()["id"]
        
        # Try to change with wrong old password
        password_data = {
            "old_password": "WrongOld123!",
            "new_password": "NewPassword456!"
        }
        response = client.post(
            f"{API_PREFIX}/clients/{client_id}/change-password",
            json=password_data
        )
        assert response.status_code == 401

    def test_change_password_client_not_found(self, client: TestClient):
        """Test password change for non-existent client fails."""
        fake_id = str(uuid4())
        password_data = {
            "old_password": "OldPassword123!",
            "new_password": "NewPassword456!"
        }
        response = client.post(
            f"{API_PREFIX}/clients/{fake_id}/change-password",
            json=password_data
        )
        assert response.status_code == 404


class TestClientAccountLocking:
    """Test client account locking and unlocking features."""

    def test_check_client_locked_status(self, client: TestClient, db: Session):
        """Test checking if client account is locked."""
        # Create client
        client_data = {
            "email": "lockcheck@example.com",
            "password": "Password123!",
            "first_name": "Lock",
            "last_name": "Check"
        }
        create_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = create_response.json()["id"]
        
        response = client.get(f"{API_PREFIX}/clients/{client_id}/is-locked")
        assert response.status_code == 200
        data = response.json()
        assert "is_locked" in data
        assert data["client_id"] == client_id

    def test_unlock_client_account(self, client: TestClient, db: Session):
        """Test unlocking a client account."""
        # Create client
        client_data = {
            "email": "unlock@example.com",
            "password": "Password123!",
            "first_name": "Unlock",
            "last_name": "Test"
        }
        create_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = create_response.json()["id"]
        
        # Unlock account
        response = client.post(f"{API_PREFIX}/clients/{client_id}/unlock")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == client_id

    def test_unlock_nonexistent_client(self, client: TestClient):
        """Test unlocking non-existent client returns 404."""
        fake_id = str(uuid4())
        response = client.post(f"{API_PREFIX}/clients/{fake_id}/unlock")
        assert response.status_code == 404


class TestClientEdgeCases:
    """Test edge cases and validation."""

    def test_create_client_missing_required_fields(self, client: TestClient):
        """Test creating client without required fields fails."""
        client_data = {
            "email": "incomplete@example.com"
            # Missing password, first_name, last_name
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 422

    def test_create_client_empty_email(self, client: TestClient):
        """Test creating client with empty email fails."""
        client_data = {
            "email": "",
            "password": "Password123!",
            "first_name": "Test",
            "last_name": "User"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 422

    def test_update_client_with_preferences(self, client: TestClient, db: Session):
        """Test updating client preferences."""
        # Create client
        client_data = {
            "email": "prefs@example.com",
            "password": "Password123!",
            "first_name": "Prefs",
            "last_name": "Test"
        }
        create_response = client.post(f"{API_PREFIX}/clients", json=client_data)
        client_id = create_response.json()["id"]
        
        # Update with preferences
        update_data = {
            "preferences": {"theme": "dark", "language": "en"},
            "communication_preferences": {"email": True, "sms": False}
        }
        response = client.put(f"{API_PREFIX}/clients/{client_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["preferences"] == update_data["preferences"]
        assert data["communication_preferences"] == update_data["communication_preferences"]

    def test_client_timezone_locale(self, client: TestClient, db: Session):
        """Test client timezone and locale fields."""
        client_data = {
            "email": "locale@example.com",
            "password": "Password123!",
            "first_name": "Locale",
            "last_name": "Test"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 201
        data = response.json()
        assert data["timezone"] == "UTC"  # Default
        assert data["locale"] == "en-US"  # Default
        
        # Update timezone and locale
        client_id = data["id"]
        update_data = {
            "timezone": "America/New_York",
            "locale": "fr-FR"
        }
        update_response = client.put(f"{API_PREFIX}/clients/{client_id}", json=update_data)
        assert update_response.status_code == 200
        updated_data = update_response.json()
        assert updated_data["timezone"] == "America/New_York"
        assert updated_data["locale"] == "fr-FR"

    def test_client_phone_format(self, client: TestClient):
        """Test various phone number formats."""
        client_data = {
            "email": "phonetest@example.com",
            "password": "Password123!",
            "first_name": "Phone",
            "last_name": "Test",
            "phone": "+1-555-123-4567"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 201
        data = response.json()
        assert data["phone"] == "+1-555-123-4567"

    def test_client_date_of_birth(self, client: TestClient):
        """Test client date of birth field."""
        client_data = {
            "email": "birthday@example.com",
            "password": "Password123!",
            "first_name": "Birth",
            "last_name": "Day",
            "date_of_birth": "1995-03-20"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 201
        data = response.json()
        assert "1995-03-20" in data["date_of_birth"]

    def test_client_gender_field(self, client: TestClient):
        """Test client gender field."""
        client_data = {
            "email": "gender@example.com",
            "password": "Password123!",
            "first_name": "Gender",
            "last_name": "Test",
            "gender": "non-binary"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 201
        data = response.json()
        assert data["gender"] == "non-binary"

    def test_client_max_length_validations(self, client: TestClient):
        """Test field max length validations."""
        client_data = {
            "email": "maxlength@example.com",
            "password": "Password123!",
            "first_name": "A" * 100,  # Max length
            "last_name": "B" * 100    # Max length
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 201
        
        # Try exceeding max length
        client_data_too_long = {
            "email": "toolong@example.com",
            "password": "Password123!",
            "first_name": "A" * 101,  # Exceeds max
            "last_name": "Test"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data_too_long)
        assert response.status_code == 422

    def test_pagination_edge_cases(self, client: TestClient):
        """Test pagination with edge cases."""
        # Test with skip=0, limit=0
        response = client.get(f"{API_PREFIX}/clients?skip=0&limit=1")
        assert response.status_code == 200
        
        # Test with very large limit
        response = client.get(f"{API_PREFIX}/clients?skip=0&limit=1000")
        assert response.status_code == 200


class TestClientSecurity:
    """Test security-related features."""

    def test_password_not_returned_in_response(self, client: TestClient):
        """Test that password is never returned in API responses."""
        client_data = {
            "email": "security@example.com",
            "password": "SecretPassword123!",
            "first_name": "Security",
            "last_name": "Test"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 201
        data = response.json()
        assert "password" not in data
        assert "password_hash" not in data

    def test_password_hash_stored(self, client: TestClient, db: Session):
        """Test that password is hashed when stored."""
        from models.clients import Client
        
        client_data = {
            "email": "hashtest@example.com",
            "password": "PlainPassword123!",
            "first_name": "Hash",
            "last_name": "Test"
        }
        response = client.post(f"{API_PREFIX}/clients", json=client_data)
        assert response.status_code == 201
        client_id = response.json()["id"]
        
        # Query database directly
        db_client = db.query(Client).filter(Client.id == client_id).first()
        assert db_client is not None
        assert db_client.password_hash != "PlainPassword123!"
        assert len(db_client.password_hash) > 0

    def test_login_attempts_tracking(self, client: TestClient, db: Session):
        """Test that login attempts are tracked."""
        # Create client
        client_data = {
            "email": "attempts@example.com",
            "password": "Password123!",
            "first_name": "Attempts",
            "last_name": "Test"
        }
        client.post(f"{API_PREFIX}/clients", json=client_data)
        
        # Make failed login attempts
        login_data = {
            "email": "attempts@example.com",
            "password": "WrongPassword!"
        }
        for _ in range(3):
            response = client.post(f"{API_PREFIX}/clients/login", json=login_data)
            assert response.status_code == 401
