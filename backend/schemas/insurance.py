from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import CoverageType, ClaimType, ClaimStatus

# 11. Shipping Insurance & Claims

class ShippingInsurancePolicyBase(BaseModel):
    shipment_id: UUID
    insurance_provider: Optional[str] = Field(None, max_length=255)
    policy_number: Optional[str] = Field(None, max_length=100)
    insured_value: Decimal = Field(..., ge=0)
    premium_amount: Decimal = Field(..., ge=0)
    coverage_type: CoverageType = CoverageType.CARRIER
    policy_details: Optional[Dict[str, Any]] = None

class ShippingInsurancePolicyCreate(ShippingInsurancePolicyBase):
    pass

class ShippingInsurancePolicyUpdate(BaseModel):
    insurance_provider: Optional[str] = Field(None, max_length=255)
    policy_number: Optional[str] = Field(None, max_length=100)
    premium_amount: Optional[Decimal] = None

class ShippingInsurancePolicy(ShippingInsurancePolicyBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class ShippingClaimBase(BaseModel):
    shipment_id: UUID
    policy_id: UUID
    
    # Claim Details
    claim_number: Optional[str] = Field(None, max_length=100)
    claim_type: ClaimType
    claim_amount: Decimal = Field(..., ge=0)
    claim_description: Optional[str] = None
    
    # Status
    claim_status: ClaimStatus = ClaimStatus.FILED
    filed_date: Optional[date] = None
    resolved_date: Optional[date] = None
    
    # Documentation
    supporting_documents: Optional[List[str]] = None

class ShippingClaimCreate(ShippingClaimBase):
    pass

class ShippingClaimUpdate(BaseModel):
    claim_status: Optional[ClaimStatus] = None
    claim_amount: Optional[Decimal] = None
    resolved_date: Optional[date] = None
    supporting_documents: Optional[List[str]] = None

class ShippingClaim(ShippingClaimBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True