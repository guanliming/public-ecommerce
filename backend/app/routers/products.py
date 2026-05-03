from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import List, Optional
import json
from decimal import Decimal

from app.database import get_db
from app.models.product import Product, ProductImage, SKU, Brand, BackendCategory
from app.schemas.product import (
    ProductCreate, ProductUpdate, ProductResponse,
    ProductListResponse, PaginatedResponse
)

router = APIRouter(prefix="/api/products", tags=["商品管理"])


@router.get("/all", response_model=List[ProductListResponse])
def get_all_products(
    keyword: Optional[str] = None,
    category_id: Optional[int] = None,
    brand_id: Optional[int] = None,
    is_on_sale: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    
    if keyword:
        query = query.filter(
            or_(
                Product.title.contains(keyword),
                Product.description.contains(keyword)
            )
        )
    
    if category_id:
        query = query.filter(Product.backend_category_id == category_id)
    
    if brand_id:
        query = query.filter(Product.brand_id == brand_id)
    
    if is_on_sale is not None:
        query = query.filter(Product.is_on_sale == is_on_sale)
    
    products = query.order_by(Product.created_at.desc()).all()
    
    items = []
    for product in products:
        skus = db.query(SKU).filter(SKU.product_id == product.id).all()
        prices = [sku.price for sku in skus]
        stock = sum(sku.stock for sku in skus)
        min_price = min(prices) if prices else None
        max_price = max(prices) if prices else None
        
        brand = db.query(Brand).filter(Brand.id == product.brand_id).first()
        category = db.query(BackendCategory).filter(
            BackendCategory.id == product.backend_category_id
        ).first()
        
        items.append({
            "id": product.id,
            "title": product.title,
            "main_image": product.main_image,
            "brand_name": brand.name if brand else None,
            "category_name": category.name if category else None,
            "min_price": min_price,
            "max_price": max_price,
            "stock": stock,
            "sales_count": product.sales_count,
            "is_on_sale": product.is_on_sale,
            "created_at": product.created_at
        })
    
    return items


@router.get("", response_model=PaginatedResponse)
def get_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=1000),
    keyword: Optional[str] = None,
    category_id: Optional[int] = None,
    brand_id: Optional[int] = None,
    is_on_sale: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    
    if keyword:
        query = query.filter(
            or_(
                Product.title.contains(keyword),
                Product.description.contains(keyword)
            )
        )
    
    if category_id:
        query = query.filter(Product.backend_category_id == category_id)
    
    if brand_id:
        query = query.filter(Product.brand_id == brand_id)
    
    if is_on_sale is not None:
        query = query.filter(Product.is_on_sale == is_on_sale)
    
    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    
    products = query.order_by(Product.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = []
    for product in products:
        skus = db.query(SKU).filter(SKU.product_id == product.id).all()
        prices = [sku.price for sku in skus]
        stock = sum(sku.stock for sku in skus)
        min_price = min(prices) if prices else None
        max_price = max(prices) if prices else None
        
        brand = db.query(Brand).filter(Brand.id == product.brand_id).first()
        category = db.query(BackendCategory).filter(
            BackendCategory.id == product.backend_category_id
        ).first()
        
        items.append({
            "id": product.id,
            "title": product.title,
            "main_image": product.main_image,
            "brand_name": brand.name if brand else None,
            "category_name": category.name if category else None,
            "min_price": min_price,
            "max_price": max_price,
            "stock": stock,
            "sales_count": product.sales_count,
            "is_on_sale": product.is_on_sale,
            "created_at": product.created_at
        })
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    return product


@router.post("", response_model=ProductResponse)
def create_product(product_data: ProductCreate, db: Session = Depends(get_db)):
    product = Product(
        title=product_data.title,
        description=product_data.description,
        main_image=product_data.main_image,
        brand_id=product_data.brand_id,
        backend_category_id=product_data.backend_category_id,
        is_on_sale=product_data.is_on_sale,
        is_new=product_data.is_new,
        is_hot=product_data.is_hot,
        sort_order=product_data.sort_order
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    if product_data.images:
        for img in product_data.images:
            product_image = ProductImage(
                product_id=product.id,
                image_url=img.image_url,
                sort_order=img.sort_order
            )
            db.add(product_image)
    
    if product_data.skus:
        for sku_data in product_data.skus:
            sku = SKU(
                product_id=product.id,
                sku_code=sku_data.sku_code,
                barcode=sku_data.barcode,
                price=sku_data.price,
                original_price=sku_data.original_price,
                cost_price=sku_data.cost_price,
                stock=sku_data.stock,
                weight=sku_data.weight,
                specs=sku_data.specs,
                image_url=sku_data.image_url,
                is_active=sku_data.is_active
            )
            db.add(sku)
    
    db.commit()
    db.refresh(product)
    return product


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int, 
    product_data: ProductUpdate, 
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    
    update_data = product_data.model_dump(exclude_unset=True, exclude={"images", "skus"})
    for key, value in update_data.items():
        setattr(product, key, value)
    
    if product_data.images is not None:
        db.query(ProductImage).filter(ProductImage.product_id == product.id).delete()
        for img in product_data.images:
            product_image = ProductImage(
                product_id=product.id,
                image_url=img.image_url,
                sort_order=img.sort_order
            )
            db.add(product_image)
    
    if product_data.skus is not None:
        db.query(SKU).filter(SKU.product_id == product.id).delete()
        for sku_data in product_data.skus:
            sku = SKU(
                product_id=product.id,
                sku_code=sku_data.sku_code,
                barcode=sku_data.barcode,
                price=sku_data.price,
                original_price=sku_data.original_price,
                cost_price=sku_data.cost_price,
                stock=sku_data.stock,
                weight=sku_data.weight,
                specs=sku_data.specs,
                image_url=sku_data.image_url,
                is_active=sku_data.is_active
            )
            db.add(sku)
    
    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    
    db.delete(product)
    db.commit()
    return {"message": "删除成功"}


@router.put("/{product_id}/toggle-sale")
def toggle_sale(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    
    product.is_on_sale = not product.is_on_sale
    db.commit()
    return {"is_on_sale": product.is_on_sale}
