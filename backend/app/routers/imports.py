from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
import json
from decimal import Decimal
from datetime import datetime
import io

from app.database import get_db
from app.models.product import Product, ProductImage, SKU, Brand, BackendCategory
from app.schemas.product import ProductCreate, SKUCreate

router = APIRouter(prefix="/api/import", tags=["批量导入"])


def validate_excel_data(df):
    required_columns = ['title', 'price', 'sku_code']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise HTTPException(
            status_code=400, 
            detail=f"缺少必需列: {', '.join(missing_columns)}"
        )
    
    errors = []
    for idx, row in df.iterrows():
        row_num = idx + 2
        if pd.isna(row.get('title')) or str(row['title']).strip() == '':
            errors.append(f"第{row_num}行: 商品标题不能为空")
        if pd.isna(row.get('price')):
            errors.append(f"第{row_num}行: 价格不能为空")
        if pd.isna(row.get('sku_code')) or str(row['sku_code']).strip() == '':
            errors.append(f"第{row_num}行: SKU编码不能为空")
    
    if errors:
        raise HTTPException(status_code=400, detail="\n".join(errors))
    
    return True


def get_or_create_brand(db: Session, brand_name: str):
    if not brand_name or pd.isna(brand_name):
        return None
    
    brand_name = str(brand_name).strip()
    if not brand_name:
        return None
    
    brand = db.query(Brand).filter(Brand.name == brand_name).first()
    if not brand:
        brand = Brand(name=brand_name)
        db.add(brand)
        db.commit()
        db.refresh(brand)
    return brand


def get_or_create_category(db: Session, category_name: str, parent_id: int = None):
    if not category_name or pd.isna(category_name):
        return None
    
    category_name = str(category_name).strip()
    if not category_name:
        return None
    
    category = db.query(BackendCategory).filter(
        BackendCategory.name == category_name,
        BackendCategory.parent_id == parent_id
    ).first()
    
    if not category:
        level = 1 if parent_id is None else 2
        category = BackendCategory(
            name=category_name,
            parent_id=parent_id,
            level=level
        )
        db.add(category)
        db.commit()
        db.refresh(category)
    return category


@router.post("/products")
def import_products(
    file: UploadFile = File(..., description="Excel/CSV文件"),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(
            status_code=400, 
            detail="只支持Excel(.xlsx, .xls)和CSV格式的文件"
        )
    
    try:
        contents = file.file.read()
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))
        
        validate_excel_data(df)
        
        success_count = 0
        failed_rows = []
        
        for idx, row in df.iterrows():
            try:
                brand = get_or_create_brand(db, row.get('brand_name'))
                
                category = None
                category_name = row.get('category_name')
                if category_name and not pd.isna(category_name):
                    category = get_or_create_category(db, str(category_name))
                
                title = str(row['title']).strip()
                main_image = row.get('main_image') if pd.notna(row.get('main_image')) else None
                description = row.get('description') if pd.notna(row.get('description')) else None
                
                existing_product = db.query(Product).filter(
                    Product.title == title
                ).first()
                
                if existing_product:
                    product = existing_product
                else:
                    product = Product(
                        title=title,
                        description=description,
                        main_image=main_image,
                        brand_id=brand.id if brand else None,
                        backend_category_id=category.id if category else None,
                        is_on_sale=row.get('is_on_sale', True) if pd.notna(row.get('is_on_sale')) else True
                    )
                    db.add(product)
                    db.commit()
                    db.refresh(product)
                
                sku_code = str(row['sku_code']).strip()
                existing_sku = db.query(SKU).filter(SKU.sku_code == sku_code).first()
                
                if not existing_sku:
                    specs_dict = {}
                    if pd.notna(row.get('color')):
                        specs_dict['颜色'] = str(row['color'])
                    if pd.notna(row.get('size')):
                        specs_dict['尺寸'] = str(row['size'])
                    if pd.notna(row.get('specs')):
                        try:
                            specs_dict.update(json.loads(str(row['specs'])))
                        except:
                            pass
                    
                    specs = json.dumps(specs_dict, ensure_ascii=False) if specs_dict else None
                    
                    sku = SKU(
                        product_id=product.id,
                        sku_code=sku_code,
                        barcode=str(row['barcode']).strip() if pd.notna(row.get('barcode')) else None,
                        price=Decimal(str(row['price'])),
                        original_price=Decimal(str(row['original_price'])) if pd.notna(row.get('original_price')) else None,
                        cost_price=Decimal(str(row['cost_price'])) if pd.notna(row.get('cost_price')) else None,
                        stock=int(row['stock']) if pd.notna(row.get('stock')) else 0,
                        specs=specs,
                        image_url=str(row['sku_image']).strip() if pd.notna(row.get('sku_image')) else None
                    )
                    db.add(sku)
                
                db.commit()
                success_count += 1
                
            except Exception as e:
                failed_rows.append({
                    "row": idx + 2,
                    "title": row.get('title', ''),
                    "error": str(e)
                })
        
        return {
            "message": "导入完成",
            "success_count": success_count,
            "failed_count": len(failed_rows),
            "failed_rows": failed_rows
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件解析失败: {str(e)}")


@router.get("/template/products")
def get_import_template():
    return {
        "template_columns": [
            {"name": "title", "label": "商品标题", "required": True, "example": "iPhone 15 Pro Max"},
            {"name": "description", "label": "商品描述", "required": False, "example": "苹果最新款手机"},
            {"name": "main_image", "label": "主图URL", "required": False, "example": "https://example.com/image.jpg"},
            {"name": "brand_name", "label": "品牌名称", "required": False, "example": "苹果"},
            {"name": "category_name", "label": "分类名称", "required": False, "example": "手机"},
            {"name": "price", "label": "售价", "required": True, "example": 9999.00},
            {"name": "original_price", "label": "原价", "required": False, "example": 10999.00},
            {"name": "cost_price", "label": "成本价", "required": False, "example": 8000.00},
            {"name": "sku_code", "label": "SKU编码", "required": True, "example": "SKU001"},
            {"name": "barcode", "label": "条形码", "required": False, "example": "6901234567890"},
            {"name": "stock", "label": "库存", "required": False, "example": 100},
            {"name": "color", "label": "颜色", "required": False, "example": "黑色"},
            {"name": "size", "label": "尺寸", "required": False, "example": "256G"},
            {"name": "sku_image", "label": "SKU图片URL", "required": False, "example": "https://example.com/sku.jpg"},
            {"name": "is_on_sale", "label": "是否上架", "required": False, "example": True}
        ]
    }
