"""
Initialize default roles and permissions in the database.
This script should be run once during initial setup or after database reset.
"""
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models.base import Base
from models.roles import Role, Permission
from models.users import User
from schemas.enums import SystemRole
import uuid
from datetime import datetime


def init_permissions(db: Session) -> dict[str, Permission]:
    """Create base permissions for all resources and actions."""
    
    resources = [
        "products", "categories", "orders", "users", "roles", "permissions",
        "payments", "shipments", "returns", "reviews", "inventory",
        "clients", "addresses", "cart", "wishlists", "marketing",
        "fulfillment_centers", "analytics", "audit"
    ]
    
    actions = ["create", "read", "update", "delete", "manage"]
    
    permissions = {}
    
    for resource in resources:
        for action in actions:
            # Skip manage for most resources except specific ones
            if action == "manage" and resource not in ["users", "roles", "permissions", "system"]:
                continue
                
            permission_name = f"{resource}:{action}"
            display_name = f"{action.capitalize()} {resource.replace('_', ' ').title()}"
            
            # Check if permission already exists
            existing = db.query(Permission).filter(Permission.name == permission_name).first()
            
            if existing:
                permissions[permission_name] = existing
                continue
            
            permission = Permission(
                id=uuid.uuid4(),
                name=permission_name,
                display_name=display_name,
                description=f"Allows {action} operations on {resource}",
                resource=resource,
                action=action,
                is_system=True,
                is_active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            db.add(permission)
            permissions[permission_name] = permission
    
    db.commit()
    print(f"✓ Created {len(permissions)} permissions")
    return permissions


def init_roles(db: Session, permissions: dict[str, Permission]) -> dict[str, Role]:
    """Create base system roles with their permissions."""
    
    roles_config = {
        SystemRole.SUPERADMIN.value: {
            "display_name": "Super Administrator",
            "description": "Full system access with all permissions",
            "permissions": list(permissions.values())  # All permissions
        },
        SystemRole.ADMIN.value: {
            "display_name": "Administrator",
            "description": "Administrative access to manage most resources",
            "permissions": [
                p for p in permissions.values()
                if p.resource not in ["permissions", "system"]
            ]
        },
        SystemRole.STAFF.value: {
            "display_name": "Staff Member",
            "description": "Staff access to manage orders, products, and customer support",
            "permissions": [
                p for p in permissions.values()
                if p.resource in ["products", "categories", "orders", "inventory", 
                                 "shipments", "returns", "reviews", "clients", "addresses"]
                and p.action in ["read", "update"]
            ]
        },
        SystemRole.VENDOR.value: {
            "display_name": "Vendor",
            "description": "Vendor access to manage their own products and orders",
            "permissions": [
                p for p in permissions.values()
                if p.resource in ["products", "categories", "inventory", "orders"]
                and p.action in ["create", "read", "update"]
            ]
        },
        SystemRole.CUSTOMER.value: {
            "display_name": "Customer",
            "description": "Standard customer access",
            "permissions": [
                p for p in permissions.values()
                if p.resource in ["products", "categories", "cart", "wishlists", 
                                 "orders", "addresses", "reviews", "payments"]
                and p.action in ["read", "create", "update"]
            ] + [
                p for p in permissions.values()
                if p.resource == "orders" and p.action == "read"
            ]
        }
    }
    
    roles = {}
    
    for role_name, config in roles_config.items():
        # Check if role already exists
        existing = db.query(Role).filter(Role.name == role_name).first()
        
        if existing:
            # Update permissions if role exists
            existing.permissions = config["permissions"]
            existing.display_name = config["display_name"]
            existing.description = config["description"]
            existing.updated_at = datetime.utcnow()
            roles[role_name] = existing
        else:
            # Create new role
            role = Role(
                id=uuid.uuid4(),
                name=role_name,
                display_name=config["display_name"],
                description=config["description"],
                is_system=True,
                is_active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            role.permissions = config["permissions"]
            db.add(role)
            roles[role_name] = role
    
    db.commit()
    print(f"✓ Created/Updated {len(roles)} system roles")
    return roles


def create_superadmin_user(db: Session, roles: dict[str, Role]) -> User:
    """Create a default superadmin user if it doesn't exist."""
    
    # Check if superadmin already exists
    superadmin = db.query(User).join(User.roles).filter(
        Role.name == SystemRole.SUPERADMIN.value
    ).first()
    
    if superadmin:
        print(f"✓ Superadmin user already exists: {superadmin.email}")
        return superadmin
    
    # Create default superadmin (you should change this password immediately!)
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    superadmin = User(
        id=uuid.uuid4(),
        email="admin@example.com",
        password_hash=pwd_context.hash("ChangeMe123!"),
        first_name="Super",
        last_name="Admin",
        is_active=True,
        is_verified=True,
        email_verified_at=datetime.utcnow(),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    superadmin.roles = [roles[SystemRole.SUPERADMIN.value]]
    
    db.add(superadmin)
    db.commit()
    
    print(f"✓ Created superadmin user: {superadmin.email}")
    print("⚠️  WARNING: Default password is 'ChangeMe123!' - Please change it immediately!")
    
    return superadmin


def init_database():
    """Main function to initialize roles and permissions."""
    print("Starting database initialization...")
    
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Initialize permissions
        print("\n1. Initializing permissions...")
        permissions = init_permissions(db)
        
        # Initialize roles
        print("\n2. Initializing roles...")
        roles = init_roles(db, permissions)
        
        # Create superadmin user
        print("\n3. Creating superadmin user...")
        create_superadmin_user(db, roles)
        
        print("\n✅ Database initialization completed successfully!")
        print("\nSystem Roles Created:")
        for role_name in [SystemRole.SUPERADMIN.value, SystemRole.ADMIN.value, 
                         SystemRole.STAFF.value, SystemRole.VENDOR.value, 
                         SystemRole.CUSTOMER.value]:
            role = roles[role_name]
            print(f"  - {role.display_name}: {len(role.permissions)} permissions")
        
    except Exception as e:
        print(f"\n❌ Error during initialization: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
