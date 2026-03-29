from decimal import Decimal
from typing import List, Optional
from ninja import Schema
from pydantic import Field


class ProductCreateSchema(Schema):
    name: str
    description: Optional[str] = ""
    price: Decimal
    stock: int = Field(0, ge=0)
    is_active: bool = True


class ProductUpdateSchema(Schema):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    stock: Optional[int] = Field(0, ge=0)
    is_active: Optional[bool] = None


class ProductOutSchema(Schema):
    id: int
    name: str
    description: str
    price: Decimal
    stock: int
    is_active: bool


class CartItemCreateSchema(Schema):
    product_id: int
    quantity: int = Field(1, ge=1)


class CartItemUpdateSchema(Schema):
    quantity: int = Field(1, ge=1)


class CartItemOutSchema(Schema):
    id: int
    product_id: int
    product_name: str
    price: Decimal
    quantity: int
    subtotal: Decimal


class CartOutSchema(Schema):
    id: int
    user_id: int
    items: List[CartItemOutSchema]
    total_amount: Decimal


class OrderItemOutSchema(Schema):
    id: int
    product_id: int
    product_name: str
    price: Decimal
    quantity: int
    subtotal: Decimal


class OrderOutSchema(Schema):
    id: int
    user_id: int
    status: str
    total_amount: Decimal
    items: List[OrderItemOutSchema]
    created_at: str


class OrderStatusUpdateSchema(Schema):
    status: str
