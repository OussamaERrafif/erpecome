# RBAC Implementation & Client Model Migration

This document describes the major changes made to implement Role-Based Access Control (RBAC) and separate the Client model from the User model.

## Overview

### Key Changes

1. **Separated User and Client Models**
   - `User`: Internal staff/admin accounts with role-based permissions
   - `Client`: Customer-facing accounts for e-commerce functionality

2. **Implemented RBAC System**
   - `Role`: Groups of permissions that can be assigned to users
   - `Permission`: Granular access controls for resources and actions
   - Flexible many-to-many relationships between users, roles, and permissions

3. **Updated All Client-Related Models**
   - Cart, Orders, Addresses, Reviews, Wishlists now use `Client` instead of `User`

## New Models

### `models/roles.py`

#### Role Model
- `name`: Unique identifier (e.g., 'admin', 'manager', 'sales_rep')
- `display_name`: Human-readable name
- `description`: Role description
- `is_system`: System roles cannot be deleted
- `is_active`: Enable/disable roles
- **Relationships**: Many-to-many with Users and Permissions

#### Permission Model
- `name`: Unique identifier (e.g., 'products.create', 'orders.read')
- `display_name`: Human-readable name
- `description`: Permission description
- `resource`: Resource type (e.g., 'products', 'orders')
- `action`: Action type (e.g., 'create', 'read', 'update', 'delete')
- `is_system`: System permissions cannot be deleted
- `is_active`: Enable/disable permissions
- **Relationships**: Many-to-many with Roles

### `models/clients.py`

#### Client Model
Customer-facing accounts with the following features:
- **Authentication**: Email, password, login tracking
- **Profile**: Name, phone, date of birth, gender, avatar
- **Verification**: Email and phone verification
- **Security**: Account locking after failed login attempts
- **Preferences**: Timezone, locale, communication preferences
- **Marketing**: Newsletter and marketing consent flags
- **Relationships**: Addresses, Orders, Reviews, Wishlists, Cart

#### ClientVerification Model
- Email and phone verification codes
- Expiration handling
- Single-use tokens

#### ClientSession Model
- Session management
- IP and user agent tracking
- Session expiration

## Updated Models

### `models/users.py`
- **Added**: `roles` relationship (many-to-many)
- **Removed**: Customer-facing relationships (now on Client)
- **Purpose**: Internal staff accounts with role-based permissions

### Customer-Facing Models (Updated to use Client)
- `models/cart.py`: Changed `user_id` → `client_id`, `user` → `client`
- `models/orders.py`: Changed `user_id` → `client_id`, `user` → `client`
- `models/addresses.py`: Changed `user_id` → `client_id`, `user` → `client`
- `models/reviews.py`: Changed `user_id` → `client_id`, `user` → `client`
- `models/wishlists.py`: Changed `user_id` → `client_id`, `user` → `client`

## Schemas

### `schemas/roles.py`

#### Permission Schemas
- `PermissionBase`: Base fields
- `PermissionCreate`: Create new permission
- `PermissionUpdate`: Update existing permission
- `Permission`: Full permission response

#### Role Schemas
- `RoleBase`: Base fields
- `RoleCreate`: Create new role with permission assignments
- `RoleUpdate`: Update role and permissions
- `Role`: Full role response with permissions
- `RoleAssignment`: User-role assignment tracking

### `schemas/clients.py`

#### Client Schemas
- `ClientBase`: Base client fields
- `ClientCreate`: Registration with password
- `ClientUpdate`: Update profile and preferences
- `Client`: Full client response
- `ClientLogin`: Login credentials
- `ClientPasswordChange`: Change password
- `ClientPasswordReset`: Password reset flow
- `ClientVerification`: Verification schemas
- `ClientSession`: Session management

### `schemas/users.py` (Updated)
- **Added**: `role_ids` field to `UserCreate` and `UserUpdate`
- **Added**: `roles` field to `User` response

## CRUD Operations

### `crud/roles.py`

#### Permission Operations
- `get_permission(db, permission_id)`: Get by ID
- `get_permission_by_name(db, name)`: Get by name
- `get_permissions(db, skip, limit, resource, action, is_active)`: List with filters
- `create_permission(db, permission)`: Create new
- `update_permission(db, permission_id, permission_update)`: Update
- `delete_permission(db, permission_id)`: Soft delete (if not system permission)

#### Role Operations
- `get_role(db, role_id)`: Get by ID with permissions
- `get_role_by_name(db, name)`: Get by name
- `get_roles(db, skip, limit, is_active)`: List with filters
- `create_role(db, role)`: Create with permissions
- `update_role(db, role_id, role_update)`: Update with permissions
- `delete_role(db, role_id)`: Soft delete (if not system role)
- `assign_permissions_to_role(db, role_id, permission_ids)`: Assign permissions
- `remove_permissions_from_role(db, role_id, permission_ids)`: Remove permissions

### `crud/clients.py`

#### Client Operations
- `get_client(db, client_id)`: Get by ID
- `get_client_by_email(db, email)`: Get by email
- `get_clients(db, skip, limit, is_active, is_verified, search)`: List with filters
- `create_client(db, client)`: Register new client with password hashing
- `update_client(db, client_id, client_update)`: Update profile
- `delete_client(db, client_id)`: Soft delete
- `verify_client_password(db, email, password)`: Authenticate
- `update_client_password(db, client_id, new_password)`: Change password
- `update_last_login(db, client_id, ip_address)`: Track login
- `increment_login_attempts(db, client_id)`: Track failed logins
- `is_client_locked(db, client_id)`: Check if account locked
- `unlock_client_account(db, client_id)`: Admin unlock

### `crud/users.py` (Updated)

#### Added Role Management
- `assign_roles_to_user(db, user_id, role_ids)`: Replace all user roles
- `add_role_to_user(db, user_id, role_id)`: Add single role
- `remove_role_from_user(db, user_id, role_id)`: Remove single role
- `get_user_permissions(db, user_id)`: Get all permissions from user's roles
- `user_has_permission(db, user_id, permission_name)`: Check specific permission

## API Routes

### `/api/v1/roles` Router

#### Permission Endpoints
- `POST /permissions`: Create permission
- `GET /permissions`: List permissions (with filters: resource, action, is_active)
- `GET /permissions/{permission_id}`: Get specific permission
- `PUT /permissions/{permission_id}`: Update permission
- `DELETE /permissions/{permission_id}`: Delete permission (not system permissions)

#### Role Endpoints
- `POST /roles`: Create role with permissions
- `GET /roles`: List roles (with filter: is_active)
- `GET /roles/{role_id}`: Get specific role with permissions
- `PUT /roles/{role_id}`: Update role
- `DELETE /roles/{role_id}`: Delete role (not system roles)
- `POST /roles/{role_id}/permissions`: Assign permissions to role
- `DELETE /roles/{role_id}/permissions`: Remove permissions from role

### `/api/v1/clients` Router

#### Client Endpoints
- `POST /clients`: Register new client
- `GET /clients`: List clients (with filters: is_active, is_verified, search)
- `GET /clients/{client_id}`: Get specific client
- `PUT /clients/{client_id}`: Update client profile
- `DELETE /clients/{client_id}`: Soft delete client
- `POST /clients/login`: Client authentication
- `POST /clients/{client_id}/change-password`: Change password
- `POST /clients/{client_id}/unlock`: Unlock account (admin)
- `GET /clients/{client_id}/is-locked`: Check lock status

## Database Schema Changes

### New Tables

1. **roles**
   - id, name, display_name, description
   - is_system, is_active
   - created_at, updated_at, deleted_at

2. **permissions**
   - id, name, display_name, description
   - resource, action
   - is_system, is_active
   - created_at, updated_at, deleted_at

3. **role_permissions** (association table)
   - role_id, permission_id
   - created_at

4. **user_roles** (association table)
   - user_id, role_id
   - created_at

5. **clients**
   - id, email, password_hash
   - first_name, last_name, phone, date_of_birth, gender
   - is_active, is_verified, email_verified_at
   - phone_verified, phone_verified_at
   - profile_image_url, avatar_url
   - timezone, locale
   - last_login_at, last_login_ip
   - login_attempts, account_locked_until
   - preferences (JSON), communication_preferences (JSON)
   - newsletter_subscribed, marketing_consent
   - created_at, updated_at, deleted_at

6. **client_verifications**
   - id, client_id, verification_type
   - verification_code, token_hash
   - expires_at, is_used
   - created_at, updated_at

7. **client_sessions**
   - id, client_id, session_token
   - ip_address, user_agent
   - expires_at, is_active
   - created_at, updated_at

### Updated Tables

1. **users**
   - Added relationship to roles via user_roles table

2. **carts**
   - Changed: `user_id` → `client_id`
   - Foreign key now references `clients.id`

3. **orders**
   - Changed: `user_id` → `client_id`
   - Foreign key now references `clients.id`

4. **addresses**
   - Changed: `user_id` → `client_id`
   - Foreign key now references `clients.id`

5. **reviews**
   - Changed: `user_id` → `client_id`
   - Foreign key now references `clients.id`

6. **wishlists**
   - Changed: `user_id` → `client_id`
   - Foreign key now references `clients.id`

## Migration Guide

### For Existing Data

If you have existing data, you'll need to:

1. **Create migration script** to:
   - Create new `clients` table
   - Migrate user data to clients table (for customer accounts)
   - Update foreign keys in cart, orders, addresses, reviews, wishlists
   - Create default roles and permissions

2. **Seed default roles and permissions**:
   ```python
   # Example default permissions
   - products.create, products.read, products.update, products.delete
   - orders.create, orders.read, orders.update, orders.delete
   - users.create, users.read, users.update, users.delete
   - clients.read, clients.update
   - roles.create, roles.read, roles.update, roles.delete
   - permissions.create, permissions.read, permissions.update, permissions.delete
   
   # Example default roles
   - admin: All permissions
   - manager: Most permissions except user/role management
   - sales_rep: Read products/orders, create/update orders
   - support: Read clients/orders, update orders
   ```

## Usage Examples

### Creating Roles and Permissions

```python
# Create permissions
POST /api/v1/permissions
{
  "name": "products.create",
  "display_name": "Create Products",
  "description": "Allows creating new products",
  "resource": "products",
  "action": "create",
  "is_system": false,
  "is_active": true
}

# Create role with permissions
POST /api/v1/roles
{
  "name": "product_manager",
  "display_name": "Product Manager",
  "description": "Can manage all products",
  "permission_ids": ["<permission_id_1>", "<permission_id_2>"],
  "is_system": false,
  "is_active": true
}
```

### Creating Users with Roles

```python
POST /api/v1/users
{
  "email": "admin@example.com",
  "password": "secure_password",
  "first_name": "Admin",
  "last_name": "User",
  "role_ids": ["<admin_role_id>"]
}
```

### Client Registration and Login

```python
# Register client
POST /api/v1/clients
{
  "email": "customer@example.com",
  "password": "secure_password",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890",
  "newsletter_subscribed": true
}

# Client login
POST /api/v1/clients/login
{
  "email": "customer@example.com",
  "password": "secure_password"
}
```

### Checking User Permissions

```python
from crud.users import get_user_permissions, user_has_permission

# Get all permissions for a user
permissions = get_user_permissions(db, user_id)
# Returns: ['products.create', 'products.read', 'orders.read', ...]

# Check specific permission
has_access = user_has_permission(db, user_id, 'products.create')
# Returns: True or False
```

## Security Features

### Client Security
- **Password Hashing**: Using bcrypt via passlib
- **Account Locking**: After 5 failed login attempts, account locks for 30 minutes
- **Login Tracking**: IP address and timestamp tracking
- **Session Management**: Token-based sessions with expiration

### RBAC Security
- **System Protection**: System roles and permissions cannot be deleted
- **Soft Deletes**: All entities support soft deletion
- **Granular Permissions**: Resource + Action based permission model
- **Flexible Roles**: Admins can create custom roles with any permission combination

## Next Steps

1. **Implement Authentication Middleware**
   - JWT token generation for clients
   - Session validation
   - Permission checking decorators

2. **Add Permission Checks to Routes**
   - Protect admin routes with role/permission checks
   - Implement resource-level authorization

3. **Create Migration Scripts**
   - Database migration for existing data
   - Seed script for default roles/permissions

4. **Add Email/SMS Verification**
   - Email verification flow
   - Phone verification with OTP

5. **Implement Password Reset**
   - Token-based password reset
   - Email notifications

6. **Add Audit Logging**
   - Track role/permission changes
   - Track client account changes

## Files Modified/Created

### Created Files
- `models/roles.py`
- `models/clients.py`
- `schemas/roles.py`
- `schemas/clients.py`
- `crud/roles.py`
- `crud/clients.py`
- `routers/roles.py`
- `routers/clients.py`

### Modified Files
- `models/__init__.py`
- `models/users.py`
- `models/cart.py`
- `models/orders.py`
- `models/addresses.py`
- `models/reviews.py`
- `models/wishlists.py`
- `schemas/__init__.py`
- `schemas/users.py`
- `crud/__init__.py`
- `crud/users.py`
- `routers/__init__.py`
- `app.py`

## API Documentation

After starting the server, visit:
- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`

All new endpoints are documented with request/response schemas.
