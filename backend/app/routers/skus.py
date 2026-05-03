from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.product import SKU, Product
from app.schemas.product import (
    SKUCreate, SKUUpdate, SKUResponse, PaginatedResponse
)

router = APIRouter(prefix="/api/skus", tags=["SKU管理"])


@router.get("", response_model=PaginatedResponse)
def get_skus(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    product_id: Optional[int] = None,
    sku_code: Optional[str] = None,
    barcode: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(SKU)
    
    if product_id:
        query = query.filter(SKU.product_id == product_id)
    
    if sku_code:
        query = query.filter(SKU.sku_code.contains(sku_code))
    
    if barcode:
        query = query.filter(SKU.barcode.contains(barcode))
    
    if is_active is not None:
        query = query.filter(SKU.is_active == is_active)
    
    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    
    skus = query.order_by(SKU.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = [SKUResponse.model_validate(sku) for sku in skus]
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/product/{product_id}", response_model=List[SKUResponse])
def get_product_skus(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    
    return db.query(SKU).filter(SKU.product_id == product_id).order_by(SKU.id).all()


@router.get("/{sku_id}", response_model=SKUResponse)
def get_sku(sku_id: int, db: Session = Depends(get_db)):
    sku = db.query(SKU).filter(SKU.id == sku_id).first()
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    return sku


@router.post("", response_model=SKUResponse)
def create_sku(sku_data: SKUCreate, product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    
    existing = db.query(SKU).filter(SKU.sku_code == sku_data.sku_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="SKU编码已存在")
    
    sku = SKU(product_id=product_id, **sku_data.model_dump())
    db.add(sku)
    db.commit()
    db.refresh(sku)
    return sku


@router.put("/{sku_id}", response_model=SKUResponse)
def update_sku(
    sku_id: int, 
    sku_data: SKUUpdate, 
    db: Session = Depends(get_db)
):
    sku = db.query(SKU).filter(SKU.id == sku_id).first()
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    
    if sku_data.sku_code and sku_data.sku_code != sku.sku_code:
        existing = db.query(SKU).filter(
            SKU.sku_code == sku_data.sku_code, SKU.id != sku_id
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="SKU编码已存在")
    
    update_data = sku_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(sku, key, value)
    
    db.commit()
    db.refresh(sku)
    return sku


@router.delete("/{sku_id}")
def delete_sku(sku_id: int, db: Session = Depends(get_db)):
    sku = db.query(SKU).filter(SKU.id == sku_id).first()
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    
    db.delete(sku)
    db.commit()
    return {"message": "删除成功"}


@router.put("/{sku_id}/stock")
def update_stock(
    sku_id: int, 
    quantity: int = Query(..., description="库存变化量，正数增加，负数减少"),
    db: Session = Depends(get_db)
):
    sku = db.query(SKU).filter(SKU.id == sku_id).first()
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    
    new_stock = sku.stock + quantity
    if new_stock < 0:
        raise HTTPException(status_code=400, detail="库存不足")
    
    sku.stock = new_stock
    db.commit()
    return {"sku_id": sku_id, "stock": sku.stock}
