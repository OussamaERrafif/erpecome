import os
import uuid
from typing import Optional
from pathlib import Path
from fastapi import UploadFile, HTTPException
import aiofiles

# Configuration
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

UPLOAD_DIR = Path("media/uploads")
PRODUCT_IMAGE_DIR = Path("static/images/products")

# Ensure directories exist
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
PRODUCT_IMAGE_DIR.mkdir(parents=True, exist_ok=True)


def validate_file(file: UploadFile) -> None:
    """Validate file extension and size"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )


def generate_unique_filename(original_filename: str) -> str:
    """Generate a unique filename while preserving the extension"""
    file_ext = Path(original_filename).suffix.lower()
    unique_name = f"{uuid.uuid4()}{file_ext}"
    return unique_name


async def save_upload_file(file: UploadFile, destination: Path) -> str:
    """Save uploaded file to destination and return the filename"""
    validate_file(file)
    
    # Generate unique filename
    filename = generate_unique_filename(file.filename)
    file_path = destination / filename
    
    # Save file
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        
        # Check file size
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB"
            )
        
        await f.write(content)
    
    return filename


async def save_product_image(file: UploadFile) -> str:
    """Save product image and return the filename"""
    return await save_upload_file(file, PRODUCT_IMAGE_DIR)


async def delete_file(filepath: Path) -> bool:
    """Delete a file if it exists"""
    try:
        if filepath.exists():
            filepath.unlink()
            return True
        return False
    except Exception as e:
        print(f"Error deleting file {filepath}: {e}")
        return False


def get_file_url(filename: str, file_type: str = "product") -> str:
    """Generate URL for accessing the file"""
    if file_type == "product":
        return f"/static/images/products/{filename}"
    return f"/media/uploads/{filename}"
