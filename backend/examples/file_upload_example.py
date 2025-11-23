"""
Example of how to add file upload to the products router.
Add these endpoints to routers/products.py
"""

from fastapi import UploadFile, File, HTTPException
from utils import save_product_image, get_file_url, delete_file
from pathlib import Path

# Add this endpoint to your products router

@router.post("/products/{product_id}/image")
async def upload_product_image(
    product_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_database)
):
    """
    Upload an image for a product
    """
    # Check if product exists
    from crud.products import get_product
    product = get_product(db, product_id)
    if not product:
        raise NotFoundException("Product", product_id)
    
    # Save the image
    filename = await save_product_image(file)
    image_url = get_file_url(filename, "product")
    
    # Update product with image URL
    # Assuming your product model has an image_url field
    product.image_url = image_url
    db.commit()
    db.refresh(product)
    
    return {
        "product_id": product_id,
        "image_url": image_url,
        "message": "Image uploaded successfully"
    }


@router.delete("/products/{product_id}/image")
async def delete_product_image(
    product_id: int,
    db: Session = Depends(get_database)
):
    """
    Delete the image for a product
    """
    from crud.products import get_product
    product = get_product(db, product_id)
    if not product:
        raise NotFoundException("Product", product_id)
    
    if product.image_url:
        # Extract filename from URL
        filename = product.image_url.split('/')[-1]
        filepath = Path("static/images/products") / filename
        
        # Delete the file
        deleted = await delete_file(filepath)
        
        # Update product
        product.image_url = None
        db.commit()
        
        return {
            "product_id": product_id,
            "message": "Image deleted successfully" if deleted else "Image already deleted"
        }
    
    return {
        "product_id": product_id,
        "message": "No image to delete"
    }


@router.post("/products/{product_id}/images")
async def upload_multiple_product_images(
    product_id: int,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_database)
):
    """
    Upload multiple images for a product
    """
    from crud.products import get_product
    product = get_product(db, product_id)
    if not product:
        raise NotFoundException("Product", product_id)
    
    uploaded_images = []
    errors = []
    
    for file in files:
        try:
            filename = await save_product_image(file)
            image_url = get_file_url(filename, "product")
            uploaded_images.append({
                "filename": filename,
                "url": image_url
            })
        except HTTPException as e:
            errors.append({
                "filename": file.filename,
                "error": e.detail
            })
    
    return {
        "product_id": product_id,
        "uploaded": len(uploaded_images),
        "images": uploaded_images,
        "errors": errors if errors else None
    }
