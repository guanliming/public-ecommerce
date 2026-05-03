from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.product import BackendCategory, FrontendCategory
from app.schemas.product import (
    BackendCategoryCreate, BackendCategoryUpdate, BackendCategoryResponse,
    FrontendCategoryCreate, FrontendCategoryUpdate, FrontendCategoryResponse
)

router = APIRouter(prefix="/api/categories", tags=["分类管理"])


def build_category_tree(categories, parent_id=None):
    tree = []
    for cat in categories:
        if cat.parent_id == parent_id:
            children = build_category_tree(categories, cat.id)
            cat_data = {
                "id": cat.id,
                "name": cat.name,
                "parent_id": cat.parent_id,
                "level": cat.level,
                "sort_order": cat.sort_order,
                "is_active": cat.is_active,
                "created_at": cat.created_at,
                "updated_at": cat.updated_at,
                "children": children
            }
            if hasattr(cat, 'icon'):
                cat_data['icon'] = cat.icon
                cat_data['banner'] = cat.banner
                cat_data['is_show'] = cat.is_show
            tree.append(cat_data)
    return sorted(tree, key=lambda x: x['sort_order'])


@router.get("/backend", response_model=List)
def get_backend_categories(
    as_tree: bool = Query(True),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(BackendCategory)
    if is_active is not None:
        query = query.filter(BackendCategory.is_active == is_active)
    
    categories = query.order_by(BackendCategory.sort_order, BackendCategory.id).all()
    
    if as_tree:
        return build_category_tree(categories)
    return categories


@router.get("/backend/{category_id}", response_model=BackendCategoryResponse)
def get_backend_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(BackendCategory).filter(
        BackendCategory.id == category_id
    ).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    return category


@router.post("/backend", response_model=BackendCategoryResponse)
def create_backend_category(
    category_data: BackendCategoryCreate, 
    db: Session = Depends(get_db)
):
    if category_data.parent_id:
        parent = db.query(BackendCategory).filter(
            BackendCategory.id == category_data.parent_id
        ).first()
        if not parent:
            raise HTTPException(status_code=400, detail="父分类不存在")
        category_data.level = parent.level + 1
    
    category = BackendCategory(**category_data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.put("/backend/{category_id}", response_model=BackendCategoryResponse)
def update_backend_category(
    category_id: int, 
    category_data: BackendCategoryUpdate, 
    db: Session = Depends(get_db)
):
    category = db.query(BackendCategory).filter(
        BackendCategory.id == category_id
    ).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    if category_data.parent_id and category_data.parent_id != category.parent_id:
        if category_data.parent_id == category_id:
            raise HTTPException(status_code=400, detail="不能将自己设为父分类")
        parent = db.query(BackendCategory).filter(
            BackendCategory.id == category_data.parent_id
        ).first()
        if not parent:
            raise HTTPException(status_code=400, detail="父分类不存在")
        category_data.level = parent.level + 1
    
    update_data = category_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(category, key, value)
    
    db.commit()
    db.refresh(category)
    return category


@router.delete("/backend/{category_id}")
def delete_backend_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(BackendCategory).filter(
        BackendCategory.id == category_id
    ).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    children = db.query(BackendCategory).filter(
        BackendCategory.parent_id == category_id
    ).all()
    if children:
        raise HTTPException(status_code=400, detail="该分类下有子分类，无法删除")
    
    if category.products:
        raise HTTPException(status_code=400, detail="该分类下有商品，无法删除")
    
    db.delete(category)
    db.commit()
    return {"message": "删除成功"}


@router.get("/frontend", response_model=List)
def get_frontend_categories(
    as_tree: bool = Query(True),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(FrontendCategory)
    if is_active is not None:
        query = query.filter(FrontendCategory.is_active == is_active)
    
    categories = query.order_by(FrontendCategory.sort_order, FrontendCategory.id).all()
    
    if as_tree:
        return build_category_tree(categories)
    return categories


@router.get("/frontend/{category_id}", response_model=FrontendCategoryResponse)
def get_frontend_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(FrontendCategory).filter(
        FrontendCategory.id == category_id
    ).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    return category


@router.post("/frontend", response_model=FrontendCategoryResponse)
def create_frontend_category(
    category_data: FrontendCategoryCreate, 
    db: Session = Depends(get_db)
):
    if category_data.parent_id:
        parent = db.query(FrontendCategory).filter(
            FrontendCategory.id == category_data.parent_id
        ).first()
        if not parent:
            raise HTTPException(status_code=400, detail="父分类不存在")
        category_data.level = parent.level + 1
    
    category = FrontendCategory(**category_data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.put("/frontend/{category_id}", response_model=FrontendCategoryResponse)
def update_frontend_category(
    category_id: int, 
    category_data: FrontendCategoryUpdate, 
    db: Session = Depends(get_db)
):
    category = db.query(FrontendCategory).filter(
        FrontendCategory.id == category_id
    ).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    if category_data.parent_id and category_data.parent_id != category.parent_id:
        if category_data.parent_id == category_id:
            raise HTTPException(status_code=400, detail="不能将自己设为父分类")
        parent = db.query(FrontendCategory).filter(
            FrontendCategory.id == category_data.parent_id
        ).first()
        if not parent:
            raise HTTPException(status_code=400, detail="父分类不存在")
        category_data.level = parent.level + 1
    
    update_data = category_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(category, key, value)
    
    db.commit()
    db.refresh(category)
    return category


@router.delete("/frontend/{category_id}")
def delete_frontend_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(FrontendCategory).filter(
        FrontendCategory.id == category_id
    ).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    children = db.query(FrontendCategory).filter(
        FrontendCategory.parent_id == category_id
    ).all()
    if children:
        raise HTTPException(status_code=400, detail="该分类下有子分类，无法删除")
    
    db.delete(category)
    db.commit()
    return {"message": "删除成功"}
