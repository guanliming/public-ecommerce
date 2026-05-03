from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Float, DECIMAL
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Brand(Base):
    __tablename__ = "brands"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    logo = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    products = relationship("Product", back_populates="brand")


class BackendCategory(Base):
    __tablename__ = "backend_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    parent_id = Column(Integer, ForeignKey("backend_categories.id"), nullable=True)
    level = Column(Integer, default=1)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    parent = relationship("BackendCategory", remote_side=[id], backref="children")
    products = relationship("Product", back_populates="backend_category")


class FrontendCategory(Base):
    __tablename__ = "frontend_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    parent_id = Column(Integer, ForeignKey("frontend_categories.id"), nullable=True)
    icon = Column(String(500), nullable=True)
    banner = Column(String(500), nullable=True)
    level = Column(Integer, default=1)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    is_show = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    parent = relationship("FrontendCategory", remote_side=[id], backref="children")


class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    main_image = Column(String(500), nullable=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=True)
    backend_category_id = Column(Integer, ForeignKey("backend_categories.id"), nullable=True)
    
    is_on_sale = Column(Boolean, default=True)
    is_new = Column(Boolean, default=False)
    is_hot = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)
    
    sales_count = Column(Integer, default=0)
    review_count = Column(Integer, default=0)
    avg_rating = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    brand = relationship("Brand", back_populates="products")
    backend_category = relationship("BackendCategory", back_populates="products")
    skus = relationship("SKU", back_populates="product", cascade="all, delete-orphan")
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")
    reviews = relationship("ProductReview", back_populates="product")


class ProductImage(Base):
    __tablename__ = "product_images"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    image_url = Column(String(500), nullable=False)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    product = relationship("Product", back_populates="images")


class SKU(Base):
    __tablename__ = "skus"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    sku_code = Column(String(100), unique=True, nullable=False)
    barcode = Column(String(100), nullable=True)
    
    price = Column(DECIMAL(10, 2), nullable=False)
    original_price = Column(DECIMAL(10, 2), nullable=True)
    cost_price = Column(DECIMAL(10, 2), nullable=True)
    
    stock = Column(Integer, default=0)
    weight = Column(Float, nullable=True)
    
    specs = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    product = relationship("Product", back_populates="skus")


class ProductReview(Base):
    __tablename__ = "product_reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    user_id = Column(Integer, nullable=False)
    user_name = Column(String(100), nullable=False)
    user_avatar = Column(String(500), nullable=True)
    
    order_id = Column(Integer, nullable=True)
    sku_id = Column(Integer, ForeignKey("skus.id"), nullable=True)
    sku_specs = Column(Text, nullable=True)
    
    rating = Column(Integer, default=5)
    content = Column(Text, nullable=False)
    images = Column(Text, nullable=True)
    videos = Column(Text, nullable=True)
    
    is_anonymous = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=True)
    
    status = Column(String(20), default="pending")
    
    reply_content = Column(Text, nullable=True)
    reply_at = Column(DateTime, nullable=True)
    is_blocked = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    product = relationship("Product", back_populates="reviews")
