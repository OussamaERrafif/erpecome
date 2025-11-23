"""
Example usage of the RBAC system in route handlers.
This file demonstrates various ways to use permissions and roles.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from database import get_db
from dependencies import get_current_user
from models.users import User
from models.products import Product
from schemas.products import ProductCreate, ProductUpdate, ProductResponse
from schemas.enums import SystemRole
from utils.permissions import (
    require_permission,
    require_role,
    require_any_role,
    require_superadmin,
    check_permission,
    is_superadmin
)

router = APIRouter(prefix="/api/examples", tags=["examples"])


# Example 1: Using require_permission decorator
@router.post("/products", response_model=ProductResponse)
@require_permission("products", "create")
async def create_product_example(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Only users with 'products:create' permission can create products.
    Superadmin automatically has this permission.
    """
    # Create product logic here
    return {"message": "Product created"}


# Example 2: Using require_role decorator
@router.get("/admin/stats")
@require_role("admin")
async def admin_stats_example(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Only users with 'admin' role can access this endpoint.
    """
    return {"message": "Admin statistics"}


# Example 3: Using require_any_role decorator
@router.get("/staff/dashboard")
@require_any_role("admin", "staff", "superadmin")
async def staff_dashboard_example(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Users with admin, staff, or superadmin role can access this.
    """
    return {"message": "Staff dashboard"}


# Example 4: Using require_superadmin decorator
@router.delete("/system/clear-cache")
@require_superadmin
async def clear_system_cache_example(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Only superadmin can perform system-level operations.
    """
    return {"message": "Cache cleared"}


# Example 5: Manual permission checking
@router.put("/products/{product_id}")
async def update_product_example(
    product_id: UUID,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Manually check permission with custom error handling.
    """
    # Check if user can update products
    if not current_user.has_permission("products", "update"):
        raise HTTPException(
            status_code=403,
            detail="You don't have permission to update products"
        )
    
    # Update product logic here
    return {"message": "Product updated"}


# Example 6: Conditional logic based on permissions
@router.get("/products/{product_id}")
async def get_product_example(
    product_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Show different data based on user permissions.
    """
    # Get product (simplified)
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Basic product info for everyone
    response = {
        "id": product.id,
        "name": product.name,
        "price": product.price
    }
    
    # Add sensitive data if user has permission
    if current_user.has_permission("products", "manage"):
        response["cost"] = product.cost
        response["supplier_info"] = "sensitive data"
    
    return response


# Example 7: Using check_permission helper
@router.post("/products/{product_id}/discount")
async def apply_discount_example(
    product_id: UUID,
    discount_percent: float,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Different behavior based on permission level.
    """
    from utils.permissions import check_permission
    
    # Anyone can apply small discounts
    if discount_percent <= 10:
        pass  # Allow
    # Only privileged users can apply large discounts
    elif discount_percent > 10 and check_permission(current_user, "products", "manage"):
        pass  # Allow
    else:
        raise HTTPException(
            status_code=403,
            detail="You can only apply discounts up to 10%"
        )
    
    return {"message": f"Discount of {discount_percent}% applied"}


# Example 8: Using is_superadmin helper
@router.delete("/products/{product_id}")
async def delete_product_example(
    product_id: UUID,
    force: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Normal delete for regular users, force delete for superadmin.
    """
    # Check basic delete permission
    if not current_user.has_permission("products", "delete"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # Force delete only for superadmin
    if force and not is_superadmin(current_user):
        raise HTTPException(
            status_code=403,
            detail="Only superadmin can force delete"
        )
    
    if force:
        # Permanently delete
        pass
    else:
        # Soft delete
        pass
    
    return {"message": "Product deleted"}


# Example 9: Checking multiple permissions
@router.post("/products/{product_id}/publish")
async def publish_product_example(
    product_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Requires multiple permissions.
    """
    # Need both update and manage permissions
    if not (current_user.has_permission("products", "update") and 
            current_user.has_permission("products", "manage")):
        raise HTTPException(
            status_code=403,
            detail="You need both update and manage permissions"
        )
    
    return {"message": "Product published"}


# Example 10: Getting user's permissions
@router.get("/me/permissions")
async def get_my_permissions_example(
    current_user: User = Depends(get_current_user)
):
    """
    List all permissions for the current user.
    """
    permissions = current_user.get_permissions()
    
    # Group by resource
    by_resource = {}
    for perm in permissions:
        resource = perm["resource"]
        if resource not in by_resource:
            by_resource[resource] = []
        by_resource[resource].append(perm["action"])
    
    return {
        "user_id": current_user.id,
        "email": current_user.email,
        "roles": [role.name for role in current_user.roles if role.is_active],
        "permissions": permissions,
        "permissions_by_resource": by_resource,
        "is_superadmin": current_user.has_role("superadmin")
    }


# Example 11: Role-based filtering
@router.get("/orders")
async def list_orders_example(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Filter orders based on user role.
    """
    from models.orders import Order
    
    # Admin/Staff see all orders
    if current_user.has_role("admin") or current_user.has_role("staff"):
        orders = db.query(Order).all()
    # Customers see only their orders
    else:
        orders = db.query(Order).filter(Order.user_id == current_user.id).all()
    
    return {"orders": orders}


# Example 12: SystemRole enum usage
@router.post("/users/{user_id}/assign-role")
@require_role("admin")
async def assign_role_example(
    user_id: UUID,
    role_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Assign a role to a user. Only superadmin can assign superadmin role.
    """
    # Prevent non-superadmin from assigning superadmin role
    if role_name == SystemRole.SUPERADMIN.value and not is_superadmin(current_user):
        raise HTTPException(
            status_code=403,
            detail="Only superadmin can assign superadmin role"
        )
    
    # Assign role logic here
    return {"message": f"Role {role_name} assigned to user {user_id}"}
