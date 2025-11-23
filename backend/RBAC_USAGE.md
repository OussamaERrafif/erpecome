# Role-Based Access Control (RBAC) System

This document describes the RBAC implementation for the e-commerce backend.

## Overview

The system implements a comprehensive role-based access control with:
- **System Roles**: Predefined roles (superadmin, admin, staff, vendor, customer)
- **Permissions**: Granular resource-action permissions
- **User Methods**: Easy permission checking on User model
- **Decorators**: Route protection decorators

## System Roles

### 1. Superadmin (`superadmin`)
- Full system access
- All permissions automatically granted
- Cannot be deleted (system role)
- Use for: System administrators

### 2. Admin (`admin`)
- Administrative access to most resources
- Cannot manage permissions or system settings
- Use for: Platform administrators

### 3. Staff (`staff`)
- Access to manage orders, products, inventory
- Read/Update permissions for customer-facing operations
- Use for: Customer support, warehouse staff

### 4. Vendor (`vendor`)
- Manage their own products and inventory
- View and manage their orders
- Use for: Third-party sellers

### 5. Customer (`customer`)
- Standard customer operations
- Manage cart, orders, reviews, addresses
- Use for: Regular users

## Initialization

### First-Time Setup

Run the initialization script to create default roles and permissions:

```bash
python init_roles_permissions.py
```

This will:
1. Create all base permissions for resources and actions
2. Create the 5 system roles with appropriate permissions
3. Create a default superadmin user (email: `admin@example.com`, password: `ChangeMe123!`)

⚠️ **Important**: Change the default superadmin password immediately after initialization!

## User Model Methods

### `has_permission(resource: str, action: str) -> bool`

Check if a user has a specific permission:

```python
if user.has_permission("products", "create"):
    # User can create products
    pass
```

**Note**: Superadmin automatically has all permissions.

### `has_role(role_name: str) -> bool`

Check if a user has a specific role:

```python
if user.has_role("admin"):
    # User is an admin
    pass
```

### `get_permissions() -> list[dict]`

Get all permissions for a user:

```python
permissions = user.get_permissions()
# Returns: [{"resource": "products", "action": "create", "name": "products:create", ...}, ...]
```

## Usage in Routes

### Using Decorators

```python
from fastapi import APIRouter, Depends
from models.users import User
from dependencies import get_current_user
from utils.permissions import require_permission, require_role, require_any_role

router = APIRouter()

# Require specific permission
@router.post("/products")
@require_permission("products", "create")
async def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_user)
):
    # Only users with "products:create" permission can access
    pass

# Require specific role
@router.get("/admin/dashboard")
@require_role("admin")
async def admin_dashboard(current_user: User = Depends(get_current_user)):
    # Only admins can access
    pass

# Require any of multiple roles
@router.get("/staff/reports")
@require_any_role("admin", "staff", "superadmin")
async def staff_reports(current_user: User = Depends(get_current_user)):
    # Admins, staff, or superadmins can access
    pass

# Require superadmin
from utils.permissions import require_superadmin

@router.delete("/system/reset")
@require_superadmin
async def reset_system(current_user: User = Depends(get_current_user)):
    # Only superadmin can access
    pass
```

### Manual Permission Checks

```python
from utils.permissions import check_permission, check_role, is_superadmin

@router.put("/products/{product_id}")
async def update_product(
    product_id: UUID,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_user)
):
    # Manual permission check
    if not check_permission(current_user, "products", "update"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # Or use the user method directly
    if not current_user.has_permission("products", "update"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # Check if superadmin
    if is_superadmin(current_user):
        # Special handling for superadmin
        pass
```

## Permission Format

Permissions follow the format: `{resource}:{action}`

### Resources
- `products`, `categories`, `orders`, `users`, `roles`, `permissions`
- `payments`, `shipments`, `returns`, `reviews`, `inventory`
- `clients`, `addresses`, `cart`, `wishlists`, `marketing`
- `fulfillment_centers`, `analytics`, `audit`

### Actions
- `create`: Create new resources
- `read`: View/list resources
- `update`: Modify existing resources
- `delete`: Remove resources
- `manage`: Full management (for system resources like users, roles, permissions)

### Examples
- `products:create` - Create products
- `orders:read` - View orders
- `users:manage` - Full user management
- `inventory:update` - Update inventory

## Adding Custom Roles

To add custom roles programmatically:

```python
from sqlalchemy.orm import Session
from models.roles import Role, Permission
from schemas.enums import SystemRole
import uuid

def create_custom_role(db: Session):
    # Get permissions
    read_products = db.query(Permission).filter(Permission.name == "products:read").first()
    create_orders = db.query(Permission).filter(Permission.name == "orders:create").first()
    
    # Create role
    custom_role = Role(
        id=uuid.uuid4(),
        name="custom_role",
        display_name="Custom Role",
        description="Custom role description",
        is_system=False,  # Not a system role, can be deleted
        is_active=True
    )
    
    custom_role.permissions = [read_products, create_orders]
    
    db.add(custom_role)
    db.commit()
```

## Assigning Roles to Users

```python
from models.users import User
from models.roles import Role

# Get user and role
user = db.query(User).filter(User.email == "user@example.com").first()
admin_role = db.query(Role).filter(Role.name == "admin").first()

# Assign role
user.roles.append(admin_role)
db.commit()

# Remove role
user.roles.remove(admin_role)
db.commit()
```

## Best Practices

1. **Use decorators** for route protection when possible
2. **Check permissions** at the route level, not in CRUD functions
3. **Superadmin** should be used sparingly and only for system administration
4. **Don't hardcode** role names; use `SystemRole` enum when possible
5. **Test permissions** thoroughly, especially for sensitive operations
6. **Audit changes** to roles and permissions using the audit log

## Security Considerations

- Never expose permission details to unauthorized users
- Always validate user authentication before checking permissions
- Use HTTPS in production to protect session tokens
- Implement rate limiting on authentication endpoints
- Log all permission-denied attempts for security monitoring
- Regularly review and audit role assignments

## Migration Notes

When adding new resources or actions:
1. Add permissions to the initialization script
2. Run the script to update existing roles
3. Update documentation
4. Test all affected routes
