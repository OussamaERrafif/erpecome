from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.marketing import (
    Promotion, PromotionCreate, PromotionUpdate,
    Coupon, CouponCreate, CouponUpdate,
    Campaign, CampaignCreate, CampaignUpdate
)
from crud.marketing import promotion, coupon, campaign

router = APIRouter()

# Promotion endpoints
@router.get("/promotions/", response_model=List[Promotion])
def read_promotions(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve promotions.
    """
    promotions = promotion.get_multi(db, skip=skip, limit=limit)
    return promotions

@router.post("/promotions/", response_model=Promotion)
def create_promotion(
    *,
    db: Session = Depends(get_db),
    promotion_in: PromotionCreate
) -> Any:
    """
    Create new promotion.
    """
    promotion_obj = promotion.create(db, obj_in=promotion_in)
    return promotion_obj

@router.get("/promotions/{promotion_id}", response_model=Promotion)
def read_promotion(
    *,
    db: Session = Depends(get_db),
    promotion_id: str
) -> Any:
    """
    Get promotion by ID.
    """
    promotion_obj = promotion.get(db, id=promotion_id)
    if not promotion_obj:
        raise HTTPException(status_code=404, detail="Promotion not found")
    return promotion_obj

@router.put("/promotions/{promotion_id}", response_model=Promotion)
def update_promotion(
    *,
    db: Session = Depends(get_db),
    promotion_id: str,
    promotion_in: PromotionUpdate
) -> Any:
    """
    Update a promotion.
    """
    promotion_obj = promotion.get(db, id=promotion_id)
    if not promotion_obj:
        raise HTTPException(status_code=404, detail="Promotion not found")
    promotion_obj = promotion.update(db, db_obj=promotion_obj, obj_in=promotion_in)
    return promotion_obj

@router.delete("/promotions/{promotion_id}", response_model=Promotion)
def delete_promotion(
    *,
    db: Session = Depends(get_db),
    promotion_id: str
) -> Any:
    """
    Delete a promotion.
    """
    promotion_obj = promotion.get(db, id=promotion_id)
    if not promotion_obj:
        raise HTTPException(status_code=404, detail="Promotion not found")
    promotion_obj = promotion.remove(db, id=promotion_id)
    return promotion_obj

# Coupon endpoints
@router.get("/coupons/", response_model=List[Coupon])
def read_coupons(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve coupons.
    """
    coupons = coupon.get_multi(db, skip=skip, limit=limit)
    return coupons

@router.post("/coupons/", response_model=Coupon)
def create_coupon(
    *,
    db: Session = Depends(get_db),
    coupon_in: CouponCreate
) -> Any:
    """
    Create new coupon.
    """
    coupon_obj = coupon.create(db, obj_in=coupon_in)
    return coupon_obj

@router.get("/coupons/{coupon_id}", response_model=Coupon)
def read_coupon(
    *,
    db: Session = Depends(get_db),
    coupon_id: str
) -> Any:
    """
    Get coupon by ID.
    """
    coupon_obj = coupon.get(db, id=coupon_id)
    if not coupon_obj:
        raise HTTPException(status_code=404, detail="Coupon not found")
    return coupon_obj

@router.put("/coupons/{coupon_id}", response_model=Coupon)
def update_coupon(
    *,
    db: Session = Depends(get_db),
    coupon_id: str,
    coupon_in: CouponUpdate
) -> Any:
    """
    Update a coupon.
    """
    coupon_obj = coupon.get(db, id=coupon_id)
    if not coupon_obj:
        raise HTTPException(status_code=404, detail="Coupon not found")
    coupon_obj = coupon.update(db, db_obj=coupon_obj, obj_in=coupon_in)
    return coupon_obj

@router.delete("/coupons/{coupon_id}", response_model=Coupon)
def delete_coupon(
    *,
    db: Session = Depends(get_db),
    coupon_id: str
) -> Any:
    """
    Delete a coupon.
    """
    coupon_obj = coupon.get(db, id=coupon_id)
    if not coupon_obj:
        raise HTTPException(status_code=404, detail="Coupon not found")
    coupon_obj = coupon.remove(db, id=coupon_id)
    return coupon_obj

# Campaign endpoints
@router.get("/campaigns/", response_model=List[Campaign])
def read_campaigns(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve campaigns.
    """
    campaigns = campaign.get_multi(db, skip=skip, limit=limit)
    return campaigns

@router.post("/campaigns/", response_model=Campaign)
def create_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_in: CampaignCreate
) -> Any:
    """
    Create new campaign.
    """
    campaign_obj = campaign.create(db, obj_in=campaign_in)
    return campaign_obj

@router.get("/campaigns/{campaign_id}", response_model=Campaign)
def read_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_id: str
) -> Any:
    """
    Get campaign by ID.
    """
    campaign_obj = campaign.get(db, id=campaign_id)
    if not campaign_obj:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign_obj

@router.put("/campaigns/{campaign_id}", response_model=Campaign)
def update_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_id: str,
    campaign_in: CampaignUpdate
) -> Any:
    """
    Update a campaign.
    """
    campaign_obj = campaign.get(db, id=campaign_id)
    if not campaign_obj:
        raise HTTPException(status_code=404, detail="Campaign not found")
    campaign_obj = campaign.update(db, db_obj=campaign_obj, obj_in=campaign_in)
    return campaign_obj

@router.delete("/campaigns/{campaign_id}", response_model=Campaign)
def delete_campaign(
    *,
    db: Session = Depends(get_db),
    campaign_id: str
) -> Any:
    """
    Delete a campaign.
    """
    campaign_obj = campaign.get(db, id=campaign_id)
    if not campaign_obj:
        raise HTTPException(status_code=404, detail="Campaign not found")
    campaign_obj = campaign.remove(db, id=campaign_id)
    return campaign_obj

# Bulk operations for Promotions
@router.post("/promotions/bulk", response_model=List[Promotion])
def bulk_create_promotions(
    *,
    db: Session = Depends(get_db),
    promotions_in: List[PromotionCreate]
) -> Any:
    """
    Create multiple promotions at once.
    """
    return promotion.bulk_create(db, objs_in=promotions_in)

@router.put("/promotions/bulk", response_model=List[Promotion])
def bulk_update_promotions(
    *,
    db: Session = Depends(get_db),
    promotions_in: List[dict]
) -> Any:
    """
    Update multiple promotions at once. Each object must contain 'id' field.
    """
    return promotion.bulk_update(db, objs_in=promotions_in)

@router.delete("/promotions/bulk")
def bulk_delete_promotions(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple promotions by their IDs.
    """
    count = promotion.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

# Bulk operations for Coupons
@router.post("/coupons/bulk", response_model=List[Coupon])
def bulk_create_coupons(
    *,
    db: Session = Depends(get_db),
    coupons_in: List[CouponCreate]
) -> Any:
    """
    Create multiple coupons at once.
    """
    return coupon.bulk_create(db, objs_in=coupons_in)

@router.put("/coupons/bulk", response_model=List[Coupon])
def bulk_update_coupons(
    *,
    db: Session = Depends(get_db),
    coupons_in: List[dict]
) -> Any:
    """
    Update multiple coupons at once. Each object must contain 'id' field.
    """
    return coupon.bulk_update(db, objs_in=coupons_in)

@router.delete("/coupons/bulk")
def bulk_delete_coupons(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple coupons by their IDs.
    """
    count = coupon.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

# Bulk operations for Campaigns
@router.post("/campaigns/bulk", response_model=List[Campaign])
def bulk_create_campaigns(
    *,
    db: Session = Depends(get_db),
    campaigns_in: List[CampaignCreate]
) -> Any:
    """
    Create multiple campaigns at once.
    """
    return campaign.bulk_create(db, objs_in=campaigns_in)

@router.put("/campaigns/bulk", response_model=List[Campaign])
def bulk_update_campaigns(
    *,
    db: Session = Depends(get_db),
    campaigns_in: List[dict]
) -> Any:
    """
    Update multiple campaigns at once. Each object must contain 'id' field.
    """
    return campaign.bulk_update(db, objs_in=campaigns_in)

@router.delete("/campaigns/bulk")
def bulk_delete_campaigns(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple campaigns by their IDs.
    """
    count = campaign.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
