from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.product import Brand
from app.schemas.product import (
    BrandCreate, BrandUpdate, BrandResponse, PaginatedResponse
)

router = APIRouter(prefix="/api/brands", tags=["品牌管理"])


@router.get("", response_model=PaginatedResponse)
def get_brands(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Brand)
    
    if keyword:
        query = query.filter(Brand.name.contains(keyword))
    
    if is_active is not None:
        query = query.filter(Brand.is_active == is_active)
    
    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    
    brands = query.order_by(Brand.sort_order, Brand.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = [BrandResponse.model_validate(brand) for brand in brands]
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/all", response_model=List[BrandResponse])
def get_all_brands(db: Session = Depends(get_db)):
    return db.query(Brand).filter(Brand.is_active == True).order_by(
        Brand.sort_order, Brand.name
    ).all()


@router.get("/{brand_id}", response_model=BrandResponse)
def get_brand(brand_id: int, db: Session = Depends(get_db)):
    brand = db.query(Brand).filter(Brand.id == brand_id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="品牌不存在")
    return brand


@router.post("", response_model=BrandResponse)
def create_brand(brand_data: BrandCreate, db: Session = Depends(get_db)):
    existing = db.query(Brand).filter(Brand.name == brand_data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="品牌名称已存在")
    
    brand = Brand(**brand_data.model_dump())
    db.add(brand)
    db.commit()
    db.refresh(brand)
    return brand


@router.put("/{brand_id}", response_model=BrandResponse)
def update_brand(
    brand_id: int, 
    brand_data: BrandUpdate, 
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(Brand.id == brand_id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="品牌不存在")
    
    if brand_data.name and brand_data.name != brand.name:
        existing = db.query(Brand).filter(
            Brand.name == brand_data.name, Brand.id != brand_id
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="品牌名称已存在")
    
    update_data = brand_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(brand, key, value)
    
    db.commit()
    db.refresh(brand)
    return brand


@router.delete("/{brand_id}")
def delete_brand(brand_id: int, db: Session = Depends(get_db)):
    brand = db.query(Brand).filter(Brand.id == brand_id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="品牌不存在")
    
    if brand.products:
        raise HTTPException(status_code=400, detail="该品牌下有商品，无法删除")
    
    db.delete(brand)
    db.commit()
    return {"message": "删除成功"}
