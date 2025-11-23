from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.payments import Payment, PaymentCreate, PaymentUpdate, PaymentRefund, PaymentRefundCreate, PaymentRefundUpdate
from crud.payments import payment, payment_refund

router = APIRouter()

# Payment endpoints
@router.get("/payments/", response_model=List[Payment])
def read_payments(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve payments.
    """
    payments = payment.get_multi(db, skip=skip, limit=limit)
    return payments

@router.post("/payments/", response_model=Payment)
def create_payment(
    *,
    db: Session = Depends(get_db),
    payment_in: PaymentCreate
) -> Any:
    """
    Create new payment.
    """
    payment_obj = payment.create(db, obj_in=payment_in)
    return payment_obj

@router.get("/payments/{payment_id}", response_model=Payment)
def read_payment(
    *,
    db: Session = Depends(get_db),
    payment_id: str
) -> Any:
    """
    Get payment by ID.
    """
    payment_obj = payment.get(db, id=payment_id)
    if not payment_obj:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment_obj

@router.put("/payments/{payment_id}", response_model=Payment)
def update_payment(
    *,
    db: Session = Depends(get_db),
    payment_id: str,
    payment_in: PaymentUpdate
) -> Any:
    """
    Update a payment.
    """
    payment_obj = payment.get(db, id=payment_id)
    if not payment_obj:
        raise HTTPException(status_code=404, detail="Payment not found")
    payment_obj = payment.update(db, db_obj=payment_obj, obj_in=payment_in)
    return payment_obj

# Payment Refund endpoints
@router.get("/payment-refunds/", response_model=List[PaymentRefund])
def read_payment_refunds(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve payment refunds.
    """
    refunds = payment_refund.get_multi(db, skip=skip, limit=limit)
    return refunds

@router.post("/payment-refunds/", response_model=PaymentRefund)
def create_payment_refund(
    *,
    db: Session = Depends(get_db),
    refund_in: PaymentRefundCreate
) -> Any:
    """
    Create new payment refund.
    """
    refund_obj = payment_refund.create(db, obj_in=refund_in)
    return refund_obj

@router.get("/payment-refunds/{refund_id}", response_model=PaymentRefund)
def read_payment_refund(
    *,
    db: Session = Depends(get_db),
    refund_id: str
) -> Any:
    """
    Get payment refund by ID.
    """
    refund_obj = payment_refund.get(db, id=refund_id)
    if not refund_obj:
        raise HTTPException(status_code=404, detail="Payment refund not found")
    return refund_obj

@router.put("/payment-refunds/{refund_id}", response_model=PaymentRefund)
def update_payment_refund(
    *,
    db: Session = Depends(get_db),
    refund_id: str,
    refund_in: PaymentRefundUpdate
) -> Any:
    """
    Update a payment refund.
    """
    refund_obj = payment_refund.get(db, id=refund_id)
    if not refund_obj:
        raise HTTPException(status_code=404, detail="Payment refund not found")
    refund_obj = payment_refund.update(db, db_obj=refund_obj, obj_in=refund_in)
    return refund_obj

@router.delete("/payment-refunds/{refund_id}", response_model=PaymentRefund)
def delete_payment_refund(
    *,
    db: Session = Depends(get_db),
    refund_id: str
) -> Any:
    """
    Delete a payment refund.
    """
    refund_obj = payment_refund.get(db, id=refund_id)
    if not refund_obj:
        raise HTTPException(status_code=404, detail="Payment refund not found")
    refund_obj = payment_refund.remove(db, id=refund_id)
    return refund_obj

# Bulk operations for Payment
@router.post("/payments/bulk", response_model=List[Payment])
def bulk_create_payments(
    *,
    db: Session = Depends(get_db),
    payments_in: List[PaymentCreate]
) -> Any:
    """
    Create multiple payments at once.
    """
    return payment.bulk_create(db, objs_in=payments_in)

@router.put("/payments/bulk", response_model=List[Payment])
def bulk_update_payments(
    *,
    db: Session = Depends(get_db),
    payments_in: List[dict]
) -> Any:
    """
    Update multiple payments at once. Each object must contain 'id' field.
    """
    return payment.bulk_update(db, objs_in=payments_in)

@router.delete("/payments/bulk")
def bulk_delete_payments(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple payments by their IDs.
    """
    count = payment.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

# Bulk operations for PaymentRefund
@router.post("/payment-refunds/bulk", response_model=List[PaymentRefund])
def bulk_create_payment_refunds(
    *,
    db: Session = Depends(get_db),
    payment_refunds_in: List[PaymentRefundCreate]
) -> Any:
    """
    Create multiple payment-refunds at once.
    """
    return payment_refund.bulk_create(db, objs_in=payment_refunds_in)

@router.put("/payment-refunds/bulk", response_model=List[PaymentRefund])
def bulk_update_payment_refunds(
    *,
    db: Session = Depends(get_db),
    payment_refunds_in: List[dict]
) -> Any:
    """
    Update multiple payment-refunds at once. Each object must contain 'id' field.
    """
    return payment_refund.bulk_update(db, objs_in=payment_refunds_in)

@router.delete("/payment-refunds/bulk")
def bulk_delete_payment_refunds(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple payment-refunds by their IDs.
    """
    count = payment_refund.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
