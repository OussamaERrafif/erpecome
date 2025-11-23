from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
import models.products as product_models
import schemas.products as product_schemas
from crud.products import category, product

router = APIRouter()

@router.get("/categories/", response_model=List[product_schemas.Category])
def read_categories(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve categories.
    """
    categories = category.get_multi(db, skip=skip, limit=limit)
    return categories

@router.post("/categories/", response_model=product_schemas.Category)
def create_category(
    *,
    db: Session = Depends(get_db),
    category_in: product_schemas.CategoryCreate
) -> Any:
    """
    Create new category.
    """
    category_obj = category.get_by_slug(db, slug=category_in.slug)
    if category_obj:
        raise HTTPException(
            status_code=400,
            detail="The category with this slug already exists in the system.",
        )
    category_obj = category.create(db, obj_in=category_in)
    return category_obj

@router.get("/categories/{category_id}", response_model=product_schemas.Category)
def read_category(
    *,
    db: Session = Depends(get_db),
    category_id: str
) -> Any:
    """
    Get category by ID.
    """
    category_obj = category.get(db, id=category_id)
    if not category_obj:
        raise HTTPException(status_code=404, detail="Category not found")
    return category_obj

@router.put("/categories/{category_id}", response_model=product_schemas.Category)
def update_category(
    *,
    db: Session = Depends(get_db),
    category_id: str,
    category_in: product_schemas.CategoryUpdate
) -> Any:
    """
    Update a category.
    """
    category_obj = category.get(db, id=category_id)
    if not category_obj:
        raise HTTPException(status_code=404, detail="Category not found")
    category_obj = category.update(db, db_obj=category_obj, obj_in=category_in)
    return category_obj

@router.delete("/categories/{category_id}", response_model=product_schemas.Category)
def delete_category(
    *,
    db: Session = Depends(get_db),
    category_id: str
) -> Any:
    """
    Delete a category.
    """
    category_obj = category.get(db, id=category_id)
    if not category_obj:
        raise HTTPException(status_code=404, detail="Category not found")
    category_obj = category.remove(db, id=category_id)
    return category_obj

# Product endpoints
@router.get("/products/", response_model=List[product_schemas.Product])
def read_products(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve products.
    """
    products = product.get_multi(db, skip=skip, limit=limit)
    return products

@router.post("/products/", response_model=product_schemas.Product)
def create_product(
    *,
    db: Session = Depends(get_db),
    product_in: product_schemas.ProductCreate
) -> Any:
    """
    Create new product.
    """
    product_obj = product.get_by_slug(db, slug=product_in.slug)
    if product_obj:
        raise HTTPException(
            status_code=400,
            detail="The product with this slug already exists in the system.",
        )
    product_obj = product.get_by_sku(db, sku=product_in.sku)
    if product_obj:
        raise HTTPException(
            status_code=400,
            detail="The product with this SKU already exists in the system.",
        )
    product_obj = product.create(db, obj_in=product_in)
    return product_obj

@router.get("/products/{product_id}", response_model=product_schemas.Product)
def read_product(
    *,
    db: Session = Depends(get_db),
    product_id: str
) -> Any:
    """
    Get product by ID.
    """
    product_obj = product.get(db, id=product_id)
    if not product_obj:
        raise HTTPException(status_code=404, detail="Product not found")
    return product_obj

@router.put("/products/{product_id}", response_model=product_schemas.Product)
def update_product(
    *,
    db: Session = Depends(get_db),
    product_id: str,
    product_in: product_schemas.ProductUpdate
) -> Any:
    """
    Update a product.
    """
    product_obj = product.get(db, id=product_id)
    if not product_obj:
        raise HTTPException(status_code=404, detail="Product not found")
    product_obj = product.update(db, db_obj=product_obj, obj_in=product_in)
    return product_obj

@router.delete("/products/{product_id}", response_model=product_schemas.Product)
def delete_product(
    *,
    db: Session = Depends(get_db),
    product_id: str
) -> Any:
    """
    Delete a product.
    """
    product_obj = product.get(db, id=product_id)
    if not product_obj:
        raise HTTPException(status_code=404, detail="Product not found")
    product_obj = product.remove(db, id=product_id)
    return product_obj

# Bulk operations for Category
@router.post("/categories/bulk", response_model=List[product_schemas.Category])
def bulk_create_categories(
    *,
    db: Session = Depends(get_db),
    categories_in: List[product_schemas.CategoryCreate]
) -> Any:
    """
    Create multiple categories at once.
    """
    return category.bulk_create(db, objs_in=categories_in)

@router.put("/categories/bulk", response_model=List[product_schemas.Category])
def bulk_update_categories(
    *,
    db: Session = Depends(get_db),
    categories_in: List[dict]
) -> Any:
    """
    Update multiple categories at once. Each object must contain 'id' field.
    """
    return category.bulk_update(db, objs_in=categories_in)

@router.delete("/categories/bulk")
def bulk_delete_categories(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple categories by their IDs.
    """
    count = category.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

# Bulk operations for Product
@router.post("/products/bulk", response_model=List[product_schemas.Product])
def bulk_create_products(
    *,
    db: Session = Depends(get_db),
    products_in: List[product_schemas.ProductCreate]
) -> Any:
    """
    Create multiple products at once.
    """
    return product.bulk_create(db, objs_in=products_in)

@router.put("/products/bulk", response_model=List[product_schemas.Product])
def bulk_update_products(
    *,
    db: Session = Depends(get_db),
    products_in: List[dict]
) -> Any:
    """
    Update multiple products at once. Each object must contain 'id' field.
    """
    return product.bulk_update(db, objs_in=products_in)

@router.delete("/products/bulk")
def bulk_delete_products(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple products by their IDs.
    """
    count = product.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
