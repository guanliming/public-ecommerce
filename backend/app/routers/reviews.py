from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models.product import ProductReview, Product
from app.schemas.product import (
    ProductReviewCreate, ProductReviewUpdate, ProductReviewResponse, PaginatedResponse
)

router = APIRouter(prefix="/api/reviews", tags=["商品评价管理"])


@router.get("", response_model=PaginatedResponse)
def get_reviews(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    product_id: Optional[int] = None,
    user_name: Optional[str] = None,
    status: Optional[str] = None,
    rating: Optional[int] = None,
    is_blocked: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(ProductReview)
    
    if product_id:
        query = query.filter(ProductReview.product_id == product_id)
    
    if user_name:
        query = query.filter(ProductReview.user_name.contains(user_name))
    
    if status:
        query = query.filter(ProductReview.status == status)
    
    if rating:
        query = query.filter(ProductReview.rating == rating)
    
    if is_blocked is not None:
        query = query.filter(ProductReview.is_blocked == is_blocked)
    
    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    
    reviews = query.order_by(ProductReview.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = []
    for review in reviews:
        product = db.query(Product).filter(Product.id == review.product_id).first()
        items.append({
            "id": review.id,
            "product_id": review.product_id,
            "user_id": review.user_id,
            "user_name": review.user_name,
            "user_avatar": review.user_avatar,
            "order_id": review.order_id,
            "sku_id": review.sku_id,
            "sku_specs": review.sku_specs,
            "rating": review.rating,
            "content": review.content,
            "images": review.images,
            "videos": review.videos,
            "is_anonymous": review.is_anonymous,
            "is_verified": review.is_verified,
            "status": review.status,
            "reply_content": review.reply_content,
            "reply_at": review.reply_at,
            "is_blocked": review.is_blocked,
            "created_at": review.created_at,
            "updated_at": review.updated_at,
            "product_title": product.title if product else None
        })
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{review_id}", response_model=ProductReviewResponse)
def get_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(ProductReview).filter(ProductReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="评价不存在")
    
    product = db.query(Product).filter(Product.id == review.product_id).first()
    review_data = review.__dict__
    review_data["product_title"] = product.title if product else None
    return review_data


@router.post("/approve/{review_id}", response_model=ProductReviewResponse)
def approve_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(ProductReview).filter(ProductReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="评价不存在")
    
    review.status = "approved"
    db.commit()
    db.refresh(review)
    
    product = db.query(Product).filter(Product.id == review.product_id).first()
    review_data = review.__dict__
    review_data["product_title"] = product.title if product else None
    return review_data


@router.post("/reject/{review_id}", response_model=ProductReviewResponse)
def reject_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(ProductReview).filter(ProductReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="评价不存在")
    
    review.status = "rejected"
    db.commit()
    db.refresh(review)
    
    product = db.query(Product).filter(Product.id == review.product_id).first()
    review_data = review.__dict__
    review_data["product_title"] = product.title if product else None
    return review_data


@router.post("/reply/{review_id}", response_model=ProductReviewResponse)
def reply_review(
    review_id: int, 
    reply_content: str = Query(..., description="回复内容"),
    db: Session = Depends(get_db)
):
    review = db.query(ProductReview).filter(ProductReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="评价不存在")
    
    review.reply_content = reply_content
    review.reply_at = datetime.utcnow()
    db.commit()
    db.refresh(review)
    
    product = db.query(Product).filter(Product.id == review.product_id).first()
    review_data = review.__dict__
    review_data["product_title"] = product.title if product else None
    return review_data


@router.post("/block/{review_id}", response_model=ProductReviewResponse)
def block_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(ProductReview).filter(ProductReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="评价不存在")
    
    review.is_blocked = True
    db.commit()
    db.refresh(review)
    
    product = db.query(Product).filter(Product.id == review.product_id).first()
    review_data = review.__dict__
    review_data["product_title"] = product.title if product else None
    return review_data


@router.post("/unblock/{review_id}", response_model=ProductReviewResponse)
def unblock_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(ProductReview).filter(ProductReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="评价不存在")
    
    review.is_blocked = False
    db.commit()
    db.refresh(review)
    
    product = db.query(Product).filter(Product.id == review.product_id).first()
    review_data = review.__dict__
    review_data["product_title"] = product.title if product else None
    return review_data


@router.delete("/{review_id}")
def delete_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(ProductReview).filter(ProductReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="评价不存在")
    
    db.delete(review)
    db.commit()
    return {"message": "删除成功"}
