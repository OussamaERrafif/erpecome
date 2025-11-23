"""
Tests for Products and Categories endpoints
"""
import pytest
from uuid import uuid4
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

API_PREFIX = "/api/v1"


class TestCategoryCRUD:
    """Test Category CRUD operations"""

    def test_create_category(self, client: TestClient, db: Session):
        """Test creating a new category."""
        category_data = {
            "name": "Electronics",
            "slug": f"electronics-{uuid4().hex[:8]}",
            "description": "Electronic devices and accessories",
            "sort_order": 1,
            "is_active": True
        }
        response = client.post(f"{API_PREFIX}/categories/", json=category_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == category_data["name"]
        assert data["slug"] == category_data["slug"]
        assert "id" in data

    def test_create_category_duplicate_slug(self, client: TestClient, db: Session):
        """Test creating category with duplicate slug fails."""
        slug = f"test-cat-{uuid4().hex[:8]}"
        category_data = {
            "name": "Test Category",
            "slug": slug,
            "description": "Test"
        }
        
        # Create first category
        response1 = client.post(f"{API_PREFIX}/categories/", json=category_data)
        assert response1.status_code == 200
        
        # Try to create duplicate
        response2 = client.post(f"{API_PREFIX}/categories/", json=category_data)
        assert response2.status_code == 400
        assert "slug already exists" in response2.json()["detail"]

    def test_get_categories(self, client: TestClient, db: Session):
        """Test getting list of categories."""
        # Create multiple categories
        for i in range(3):
            category_data = {
                "name": f"Category {i}",
                "slug": f"category-{i}-{uuid4().hex[:6]}"
            }
            client.post(f"{API_PREFIX}/categories/", json=category_data)
        
        response = client.get(f"{API_PREFIX}/categories/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3

    def test_get_category_by_id(self, client: TestClient, db: Session):
        """Test getting a specific category by ID."""
        # Create category
        category_data = {
            "name": "Books",
            "slug": f"books-{uuid4().hex[:8]}"
        }
        create_response = client.post(f"{API_PREFIX}/categories/", json=category_data)
        category_id = create_response.json()["id"]
        
        # Get category
        response = client.get(f"{API_PREFIX}/categories/{category_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == category_id
        assert data["name"] == category_data["name"]

    def test_get_category_not_found(self, client: TestClient, db: Session):
        """Test getting non-existent category returns 404."""
        fake_id = str(uuid4())
        response = client.get(f"{API_PREFIX}/categories/{fake_id}")
        assert response.status_code == 404

    def test_update_category(self, client: TestClient, db: Session):
        """Test updating a category."""
        # Create category
        category_data = {
            "name": "Original Name",
            "slug": f"original-{uuid4().hex[:8]}"
        }
        create_response = client.post(f"{API_PREFIX}/categories/", json=category_data)
        category_id = create_response.json()["id"]
        
        # Update category
        update_data = {
            "name": "Updated Name",
            "is_active": False
        }
        response = client.put(f"{API_PREFIX}/categories/{category_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["is_active"] is False

    def test_update_category_not_found(self, client: TestClient, db: Session):
        """Test updating non-existent category returns 404."""
        fake_id = str(uuid4())
        update_data = {"name": "Updated"}
        response = client.put(f"{API_PREFIX}/categories/{fake_id}", json=update_data)
        assert response.status_code == 404

    def test_delete_category(self, client: TestClient, db: Session):
        """Test deleting a category."""
        # Create category
        category_data = {
            "name": "To Delete",
            "slug": f"delete-{uuid4().hex[:8]}"
        }
        create_response = client.post(f"{API_PREFIX}/categories/", json=category_data)
        category_id = create_response.json()["id"]
        
        # Delete category
        response = client.delete(f"{API_PREFIX}/categories/{category_id}")
        assert response.status_code == 200
        
        # Verify deleted
        get_response = client.get(f"{API_PREFIX}/categories/{category_id}")
        assert get_response.status_code == 404

    def test_delete_category_not_found(self, client: TestClient, db: Session):
        """Test deleting non-existent category returns 404."""
        fake_id = str(uuid4())
        response = client.delete(f"{API_PREFIX}/categories/{fake_id}")
        assert response.status_code == 404


class TestProductCRUD:
    """Test Product CRUD operations"""

    @pytest.fixture
    def category_id(self, client: TestClient, db: Session):
        """Create a category for product tests."""
        category_data = {
            "name": "Test Category",
            "slug": f"test-category-{uuid4().hex[:8]}"
        }
        response = client.post(f"{API_PREFIX}/categories/", json=category_data)
        return response.json()["id"]

    def test_create_product(self, client: TestClient, db: Session, category_id: str):
        """Test creating a new product."""
        product_data = {
            "name": "Test Product",
            "slug": f"test-product-{uuid4().hex[:8]}",
            "description": "A test product",
            "category_id": category_id,
            "price": "99.99",
            "sku": f"SKU-{uuid4().hex[:8].upper()}",
            "inventory_quantity": 100,
            "is_active": True
        }
        response = client.post(f"{API_PREFIX}/products/", json=product_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == product_data["name"]
        assert data["price"] == product_data["price"]
        assert "id" in data

    def test_create_product_duplicate_slug(self, client: TestClient, db: Session, category_id: str):
        """Test creating product with duplicate slug fails."""
        slug = f"unique-slug-{uuid4().hex[:8]}"
        product_data = {
            "name": "Product 1",
            "slug": slug,
            "category_id": category_id,
            "price": "50.00",
            "sku": f"SKU1-{uuid4().hex[:8]}"
        }
        
        # Create first product
        response1 = client.post(f"{API_PREFIX}/products/", json=product_data)
        assert response1.status_code == 200
        
        # Try to create with same slug
        product_data["sku"] = f"SKU2-{uuid4().hex[:8]}"
        product_data["name"] = "Product 2"
        response2 = client.post(f"{API_PREFIX}/products/", json=product_data)
        assert response2.status_code == 400
        assert "slug already exists" in response2.json()["detail"]

    def test_create_product_duplicate_sku(self, client: TestClient, db: Session, category_id: str):
        """Test creating product with duplicate SKU fails."""
        sku = f"UNIQUE-SKU-{uuid4().hex[:8]}"
        product_data = {
            "name": "Product 1",
            "slug": f"product-1-{uuid4().hex[:8]}",
            "category_id": category_id,
            "price": "50.00",
            "sku": sku
        }
        
        # Create first product
        response1 = client.post(f"{API_PREFIX}/products/", json=product_data)
        assert response1.status_code == 200
        
        # Try to create with same SKU
        product_data["slug"] = f"product-2-{uuid4().hex[:8]}"
        product_data["name"] = "Product 2"
        response2 = client.post(f"{API_PREFIX}/products/", json=product_data)
        assert response2.status_code == 400
        assert "SKU already exists" in response2.json()["detail"]

    def test_get_products(self, client: TestClient, db: Session, category_id: str):
        """Test getting list of products."""
        # Create multiple products
        for i in range(3):
            product_data = {
                "name": f"Product {i}",
                "slug": f"product-{i}-{uuid4().hex[:6]}",
                "category_id": category_id,
                "price": f"{10 + i}.99",
                "sku": f"SKU-{i}-{uuid4().hex[:6]}"
            }
            client.post(f"{API_PREFIX}/products/", json=product_data)
        
        response = client.get(f"{API_PREFIX}/products/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3

    def test_get_product_by_id(self, client: TestClient, db: Session, category_id: str):
        """Test getting a specific product by ID."""
        # Create product
        product_data = {
            "name": "Laptop",
            "slug": f"laptop-{uuid4().hex[:8]}",
            "category_id": category_id,
            "price": "999.99",
            "sku": f"LAP-{uuid4().hex[:8]}"
        }
        create_response = client.post(f"{API_PREFIX}/products/", json=product_data)
        product_id = create_response.json()["id"]
        
        # Get product
        response = client.get(f"{API_PREFIX}/products/{product_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == product_id
        assert data["name"] == product_data["name"]

    def test_get_product_not_found(self, client: TestClient, db: Session):
        """Test getting non-existent product returns 404."""
        fake_id = str(uuid4())
        response = client.get(f"{API_PREFIX}/products/{fake_id}")
        assert response.status_code == 404

    def test_update_product(self, client: TestClient, db: Session, category_id: str):
        """Test updating a product."""
        # Create product
        product_data = {
            "name": "Original Product",
            "slug": f"original-{uuid4().hex[:8]}",
            "category_id": category_id,
            "price": "100.00",
            "sku": f"ORIG-{uuid4().hex[:8]}"
        }
        create_response = client.post(f"{API_PREFIX}/products/", json=product_data)
        product_id = create_response.json()["id"]
        
        # Update product
        update_data = {
            "name": "Updated Product",
            "price": "149.99",
            "is_active": False
        }
        response = client.put(f"{API_PREFIX}/products/{product_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Product"
        assert data["price"] == "149.99"
        assert data["is_active"] is False

    def test_update_product_not_found(self, client: TestClient, db: Session):
        """Test updating non-existent product returns 404."""
        fake_id = str(uuid4())
        update_data = {"name": "Updated"}
        response = client.put(f"{API_PREFIX}/products/{fake_id}", json=update_data)
        assert response.status_code == 404

    def test_delete_product(self, client: TestClient, db: Session, category_id: str):
        """Test deleting a product."""
        # Create product
        product_data = {
            "name": "To Delete",
            "slug": f"delete-{uuid4().hex[:8]}",
            "category_id": category_id,
            "price": "50.00",
            "sku": f"DEL-{uuid4().hex[:8]}"
        }
        create_response = client.post(f"{API_PREFIX}/products/", json=product_data)
        product_id = create_response.json()["id"]
        
        # Delete product
        response = client.delete(f"{API_PREFIX}/products/{product_id}")
        assert response.status_code == 200
        
        # Verify deleted
        get_response = client.get(f"{API_PREFIX}/products/{product_id}")
        assert get_response.status_code == 404

    def test_delete_product_not_found(self, client: TestClient, db: Session):
        """Test deleting non-existent product returns 404."""
        fake_id = str(uuid4())
        response = client.delete(f"{API_PREFIX}/products/{fake_id}")
        assert response.status_code == 404


class TestProductEdgeCases:
    """Test edge cases and validations"""

    @pytest.fixture
    def category_id(self, client: TestClient, db: Session):
        """Create a category for tests."""
        category_data = {
            "name": "Edge Case Category",
            "slug": f"edge-{uuid4().hex[:8]}"
        }
        response = client.post(f"{API_PREFIX}/categories/", json=category_data)
        return response.json()["id"]

    def test_product_price_validation(self, client: TestClient, db: Session, category_id: str):
        """Test price must be non-negative."""
        product_data = {
            "name": "Test",
            "slug": f"test-{uuid4().hex[:8]}",
            "category_id": category_id,
            "price": "-10.00",
            "sku": f"TEST-{uuid4().hex[:8]}"
        }
        response = client.post(f"{API_PREFIX}/products/", json=product_data)
        assert response.status_code == 422  # Validation error

    def test_product_inventory_validation(self, client: TestClient, db: Session, category_id: str):
        """Test inventory quantity must be non-negative."""
        product_data = {
            "name": "Test",
            "slug": f"test-{uuid4().hex[:8]}",
            "category_id": category_id,
            "price": "50.00",
            "sku": f"TEST-{uuid4().hex[:8]}",
            "inventory_quantity": -5
        }
        response = client.post(f"{API_PREFIX}/products/", json=product_data)
        assert response.status_code == 422  # Validation error

    def test_product_with_optional_fields(self, client: TestClient, db: Session, category_id: str):
        """Test creating product with all optional fields."""
        product_data = {
            "name": "Full Product",
            "slug": f"full-{uuid4().hex[:8]}",
            "description": "Complete description",
            "short_description": "Short desc",
            "category_id": category_id,
            "price": "199.99",
            "compare_at_price": "249.99",
            "cost_price": "100.00",
            "sku": f"FULL-{uuid4().hex[:8]}",
            "inventory_quantity": 50,
            "low_stock_threshold": 10,
            "weight": "1.5",
            "weight_unit": "kg",
            "is_featured": True,
            "seo_title": "SEO Title",
            "seo_description": "SEO Description"
        }
        response = client.post(f"{API_PREFIX}/products/", json=product_data)
        assert response.status_code == 200
        data = response.json()
        assert data["compare_at_price"] == "249.99"
        assert data["is_featured"] is True

    def test_category_hierarchy(self, client: TestClient, db: Session):
        """Test creating category with parent."""
        # Create parent category
        parent_data = {
            "name": "Parent Category",
            "slug": f"parent-{uuid4().hex[:8]}"
        }
        parent_response = client.post(f"{API_PREFIX}/categories/", json=parent_data)
        parent_id = parent_response.json()["id"]
        
        # Create child category
        child_data = {
            "name": "Child Category",
            "slug": f"child-{uuid4().hex[:8]}",
            "parent_id": parent_id
        }
        response = client.post(f"{API_PREFIX}/categories/", json=child_data)
        assert response.status_code == 200
        data = response.json()
        assert data["parent_id"] == parent_id


class TestBulkOperations:
    """Test bulk operations for products and categories"""

    @pytest.fixture
    def category_id(self, client: TestClient, db: Session):
        """Create a category for tests."""
        category_data = {
            "name": "Bulk Test Category",
            "slug": f"bulk-{uuid4().hex[:8]}"
        }
        response = client.post(f"{API_PREFIX}/categories/", json=category_data)
        return response.json()["id"]

    def test_create_multiple_products(self, client: TestClient, db: Session, category_id: str):
        """Test creating multiple products."""
        products_created = []
        for i in range(5):
            product_data = {
                "name": f"Bulk Product {i}",
                "slug": f"bulk-{i}-{uuid4().hex[:6]}",
                "category_id": category_id,
                "price": f"{10 * (i + 1)}.00",
                "sku": f"BULK-{i}-{uuid4().hex[:6]}"
            }
            response = client.post(f"{API_PREFIX}/products/", json=product_data)
            assert response.status_code == 200
            products_created.append(response.json()["id"])
        
        # Verify all created
        assert len(products_created) == 5
        
        # Verify can retrieve them
        for product_id in products_created:
            response = client.get(f"{API_PREFIX}/products/{product_id}")
            assert response.status_code == 200

    def test_update_multiple_products(self, client: TestClient, db: Session, category_id: str):
        """Test updating multiple products."""
        # Create products
        product_ids = []
        for i in range(3):
            product_data = {
                "name": f"Update Test {i}",
                "slug": f"update-{i}-{uuid4().hex[:6]}",
                "category_id": category_id,
                "price": "100.00",
                "sku": f"UPD-{i}-{uuid4().hex[:6]}"
            }
            response = client.post(f"{API_PREFIX}/products/", json=product_data)
            product_ids.append(response.json()["id"])
        
        # Update all products
        for product_id in product_ids:
            update_data = {"is_featured": True}
            response = client.put(f"{API_PREFIX}/products/{product_id}", json=update_data)
            assert response.status_code == 200
            assert response.json()["is_featured"] is True

    def test_delete_multiple_products(self, client: TestClient, db: Session, category_id: str):
        """Test deleting multiple products."""
        # Create products
        product_ids = []
        for i in range(3):
            product_data = {
                "name": f"Delete Test {i}",
                "slug": f"del-{i}-{uuid4().hex[:6]}",
                "category_id": category_id,
                "price": "50.00",
                "sku": f"DEL-{i}-{uuid4().hex[:6]}"
            }
            response = client.post(f"{API_PREFIX}/products/", json=product_data)
            product_ids.append(response.json()["id"])
        
        # Delete all products
        for product_id in product_ids:
            response = client.delete(f"{API_PREFIX}/products/{product_id}")
            assert response.status_code == 200
        
        # Verify all deleted
        for product_id in product_ids:
            response = client.get(f"{API_PREFIX}/products/{product_id}")
            assert response.status_code == 404
