"""
Permission utilities and decorators for role-based access control.
"""
from functools import wraps
from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session
from models.users import User
from dependencies import get_current_user
from typing import Callable, List


class PermissionDenied(HTTPException):
    """Exception raised when user lacks required permissions."""
    def __init__(self, detail: str = "You don't have permission to perform this action"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )


def require_permission(resource: str, action: str):
    """
    Decorator to require a specific permission for an endpoint.
    
    Usage:
        @router.post("/products")
        @require_permission("products", "create")
        async def create_product(current_user: User = Depends(get_current_user)):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract current_user from kwargs
            current_user = kwargs.get('current_user')
            
            # If not in kwargs, check args (assuming it's the last argument)
            if current_user is None:
                for arg in args:
                    if isinstance(arg, User):
                        current_user = arg
                        break
            
            if current_user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            # Check permission
            if not current_user.has_permission(resource, action):
                raise PermissionDenied(
                    detail=f"Permission denied: {resource}:{action}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_role(role_name: str):
    """
    Decorator to require a specific role for an endpoint.
    
    Usage:
        @router.get("/admin/dashboard")
        @require_role("admin")
        async def admin_dashboard(current_user: User = Depends(get_current_user)):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract current_user from kwargs
            current_user = kwargs.get('current_user')
            
            # If not in kwargs, check args
            if current_user is None:
                for arg in args:
                    if isinstance(arg, User):
                        current_user = arg
                        break
            
            if current_user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            # Check role
            if not current_user.has_role(role_name):
                raise PermissionDenied(
                    detail=f"Role required: {role_name}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_any_role(*role_names: str):
    """
    Decorator to require at least one of the specified roles.
    
    Usage:
        @router.get("/staff/dashboard")
        @require_any_role("admin", "staff", "superadmin")
        async def staff_dashboard(current_user: User = Depends(get_current_user)):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            current_user = kwargs.get('current_user')
            
            if current_user is None:
                for arg in args:
                    if isinstance(arg, User):
                        current_user = arg
                        break
            
            if current_user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            # Check if user has any of the required roles
            if not any(current_user.has_role(role) for role in role_names):
                raise PermissionDenied(
                    detail=f"One of these roles required: {', '.join(role_names)}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def check_permission(user: User, resource: str, action: str) -> bool:
    """
    Helper function to check if a user has a specific permission.
    
    Args:
        user: User object to check
        resource: Resource name (e.g., 'products', 'orders')
        action: Action name (e.g., 'create', 'read', 'update', 'delete')
    
    Returns:
        bool: True if user has permission, False otherwise
    """
    if user is None:
        return False
    return user.has_permission(resource, action)


def check_role(user: User, role_name: str) -> bool:
    """
    Helper function to check if a user has a specific role.
    
    Args:
        user: User object to check
        role_name: Name of the role to check
    
    Returns:
        bool: True if user has role, False otherwise
    """
    if user is None:
        return False
    return user.has_role(role_name)


def is_superadmin(user: User) -> bool:
    """
    Helper function to check if a user is a superadmin.
    
    Args:
        user: User object to check
    
    Returns:
        bool: True if user is superadmin, False otherwise
    """
    return check_role(user, "superadmin")


def require_superadmin(func: Callable):
    """
    Decorator to require superadmin role.
    
    Usage:
        @router.delete("/system/reset")
        @require_superadmin
        async def reset_system(current_user: User = Depends(get_current_user)):
            ...
    """
    return require_role("superadmin")(func)
