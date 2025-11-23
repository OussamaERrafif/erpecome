from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from models.clients import Client, ClientVerification, ClientSession
from schemas.clients import ClientCreate, ClientUpdate


def get_client(db: Session, client_id: UUID) -> Optional[Client]:
    """Get a client by ID"""
    # Convert UUID to string for SQLite compatibility
    client_id_str = str(client_id) if isinstance(client_id, UUID) else client_id
    return db.query(Client).filter(
        and_(Client.id == client_id_str, Client.deleted_at.is_(None))
    ).first()


def get_client_by_email(db: Session, email: str) -> Optional[Client]:
    """Get a client by email"""
    return db.query(Client).filter(
        and_(Client.email == email, Client.deleted_at.is_(None))
    ).first()


def get_clients(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    is_active: Optional[bool] = None,
    is_verified: Optional[bool] = None,
    search: Optional[str] = None
) -> List[Client]:
    """Get all clients with optional filters"""
    query = db.query(Client).filter(Client.deleted_at.is_(None))
    
    if is_active is not None:
        query = query.filter(Client.is_active == is_active)
    if is_verified is not None:
        query = query.filter(Client.is_verified == is_verified)
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            or_(
                Client.email.ilike(search_filter),
                Client.first_name.ilike(search_filter),
                Client.last_name.ilike(search_filter),
                Client.phone.ilike(search_filter)
            )
        )
    
    return query.offset(skip).limit(limit).all()


def create_client(db: Session, client: ClientCreate) -> Client:
    """Create a new client"""
    # Hash the password before storing
    import hashlib
    
    client_data = client.model_dump(exclude={'password'})
    client_data['password_hash'] = hashlib.sha256(client.password.encode()).hexdigest()
    
    db_client = Client(**client_data)
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client


def update_client(
    db: Session,
    client_id: UUID,
    client_update: ClientUpdate
) -> Optional[Client]:
    """Update a client"""
    # Convert UUID to string for SQLite compatibility
    client_id_str = str(client_id) if isinstance(client_id, UUID) else client_id
    db_client = get_client(db, client_id_str)
    if not db_client:
        return None
    
    update_data = client_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_client, field, value)
    
    db.commit()
    db.refresh(db_client)
    return db_client


def delete_client(db: Session, client_id: UUID) -> bool:
    """Soft delete a client"""
    # Convert UUID to string for SQLite compatibility
    client_id_str = str(client_id) if isinstance(client_id, UUID) else client_id
    db_client = get_client(db, client_id_str)
    if not db_client:
        return False
    
    from datetime import datetime
    db_client.deleted_at = datetime.utcnow()
    db.commit()
    return True


def verify_client_password(db: Session, email: str, password: str) -> Optional[Client]:
    """Verify client credentials"""
    import hashlib
    
    client = get_client_by_email(db, email)
    if not client:
        return None
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    if password_hash != client.password_hash:
        return None
    
    return client


def update_client_password(
    db: Session,
    client_id: UUID,
    new_password: str
) -> Optional[Client]:
    """Update client password"""
    import hashlib
    
    # Convert UUID to string for SQLite compatibility
    client_id_str = str(client_id) if isinstance(client_id, UUID) else client_id
    db_client = get_client(db, client_id_str)
    if not db_client:
        return None
    
    db_client.password_hash = hashlib.sha256(new_password.encode()).hexdigest()
    db.commit()
    db.refresh(db_client)
    return db_client


def update_last_login(db: Session, client_id: UUID, ip_address: Optional[str] = None) -> Optional[Client]:
    """Update client's last login timestamp and IP"""
    from datetime import datetime
    
    # Convert UUID to string for SQLite compatibility
    client_id_str = str(client_id) if isinstance(client_id, UUID) else client_id
    db_client = get_client(db, client_id_str)
    if not db_client:
        return None
    
    db_client.last_login_at = datetime.utcnow()
    if ip_address:
        db_client.last_login_ip = ip_address
    db_client.login_attempts = 0  # Reset login attempts on successful login
    
    db.commit()
    db.refresh(db_client)
    return db_client


def increment_login_attempts(db: Session, client_id: UUID) -> Optional[Client]:
    """Increment failed login attempts"""
    # Convert UUID to string for SQLite compatibility
    client_id_str = str(client_id) if isinstance(client_id, UUID) else client_id
    db_client = get_client(db, client_id_str)
    if not db_client:
        return None
    
    db_client.login_attempts += 1
    
    # Lock account after 5 failed attempts for 30 minutes
    if db_client.login_attempts >= 5:
        from datetime import datetime, timedelta
        db_client.account_locked_until = datetime.utcnow() + timedelta(minutes=30)
    
    db.commit()
    db.refresh(db_client)
    return db_client


def is_client_locked(db: Session, client_id: UUID) -> bool:
    """Check if client account is locked"""
    from datetime import datetime
    
    # Convert UUID to string for SQLite compatibility
    client_id_str = str(client_id) if isinstance(client_id, UUID) else client_id
    db_client = get_client(db, client_id_str)
    if not db_client or not db_client.account_locked_until:
        return False
    
    return db_client.account_locked_until > datetime.utcnow()


def unlock_client_account(db: Session, client_id: UUID) -> Optional[Client]:
    """Unlock a client account"""
    # Convert UUID to string for SQLite compatibility
    client_id_str = str(client_id) if isinstance(client_id, UUID) else client_id
    db_client = get_client(db, client_id_str)
    if not db_client:
        return None
    
    db_client.account_locked_until = None
    db_client.login_attempts = 0
    
    db.commit()
    db.refresh(db_client)
    return db_client
