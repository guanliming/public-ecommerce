from pydantic import BaseModel, Field
from typing import Optional, List, TypeVar, Generic
from datetime import datetime
from decimal import Decimal

T = TypeVar('T')


class BrandBase(BaseModel):
    name: str
    logo: Optional[str] = None
    description: Optional[str] = None
    sort_order: Optional[int] = 0
    is_active: Optional[bool] = True


class BrandCreate(BrandBase):
    pass


class BrandUpdate(BrandBase):
    name: Optional[str] = None


class BrandResponse(BrandBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class BackendCategoryBase(BaseModel):
    name: str
    parent_id: Optional[int] = None
    level: Optional[int] = 1
    sort_order: Optional[int] = 0
    is_active: Optional[bool] = True


class BackendCategoryCreate(BackendCategoryBase):
    pass


class BackendCategoryUpdate(BackendCategoryBase):
    name: Optional[str] = None


class BackendCategoryResponse(BackendCategoryBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class FrontendCategoryBase(BaseModel):
    name: str
    parent_id: Optional[int] = None
    icon: Optional[str] = None
    banner: Optional[str] = None
    level: Optional[int] = 1
    sort_order: Optional[int] = 0
    is_active: Optional[bool] = True
    is_show: Optional[bool] = True


class FrontendCategoryCreate(FrontendCategoryBase):
    pass


class FrontendCategoryUpdate(FrontendCategoryBase):
    name: Optional[str] = None


class FrontendCategoryResponse(FrontendCategoryBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProductImageBase(BaseModel):
    image_url: str
    sort_order: Optional[int] = 0


class ProductImageCreate(ProductImageBase):
    pass


class ProductImageResponse(ProductImageBase):
    id: int
    product_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class SKUBase(BaseModel):
    sku_code: str
    barcode: Optional[str] = None
    price: Decimal
    original_price: Optional[Decimal] = None
    cost_price: Optional[Decimal] = None
    stock: int = 0
    weight: Optional[float] = None
    specs: Optional[str] = None
    image_url: Optional[str] = None
    is_active: bool = True


class SKUCreate(SKUBase):
    pass


class SKUUpdate(SKUBase):
    sku_code: Optional[str] = None
    price: Optional[Decimal] = None


class SKUResponse(SKUBase):
    id: int
    product_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    title: str
    description: Optional[str] = None
    main_image: Optional[str] = None
    brand_id: Optional[int] = None
    backend_category_id: Optional[int] = None
    is_on_sale: Optional[bool] = True
    is_new: Optional[bool] = False
    is_hot: Optional[bool] = False
    sort_order: Optional[int] = 0


class ProductCreate(ProductBase):
    images: Optional[List[ProductImageCreate]] = None
    skus: Optional[List[SKUCreate]] = None


class ProductUpdate(ProductBase):
    title: Optional[str] = None
    images: Optional[List[ProductImageCreate]] = None
    skus: Optional[List[SKUCreate]] = None


class ProductResponse(ProductBase):
    id: int
    sales_count: int
    review_count: int
    avg_rating: float
    created_at: datetime
    updated_at: datetime
    brand: Optional[BrandResponse] = None
    backend_category: Optional[BackendCategoryResponse] = None
    images: Optional[List[ProductImageResponse]] = None
    skus: Optional[List[SKUResponse]] = None
    
    class Config:
        from_attributes = True


class ProductListResponse(BaseModel):
    id: int
    title: str
    main_image: Optional[str] = None
    brand_name: Optional[str] = None
    category_name: Optional[str] = None
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    stock: int
    sales_count: int
    is_on_sale: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class ProductReviewBase(BaseModel):
    content: str
    rating: int = 5
    images: Optional[str] = None
    videos: Optional[str] = None
    is_anonymous: bool = False


class ProductReviewCreate(ProductReviewBase):
    product_id: int
    user_id: int
    user_name: str
    user_avatar: Optional[str] = None
    order_id: Optional[int] = None
    sku_id: Optional[int] = None
    sku_specs: Optional[str] = None


class ProductReviewUpdate(BaseModel):
    content: Optional[str] = None
    rating: Optional[int] = None
    status: Optional[str] = None
    reply_content: Optional[str] = None
    is_blocked: Optional[bool] = None


class ProductReviewResponse(ProductReviewBase):
    id: int
    product_id: int
    user_id: int
    user_name: str
    user_avatar: Optional[str] = None
    order_id: Optional[int] = None
    sku_id: Optional[int] = None
    sku_specs: Optional[str] = None
    is_verified: bool
    status: str
    reply_content: Optional[str] = None
    reply_at: Optional[datetime] = None
    is_blocked: bool
    created_at: datetime
    updated_at: datetime
    product_title: Optional[str] = None
    
    class Config:
        from_attributes = True


class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int
