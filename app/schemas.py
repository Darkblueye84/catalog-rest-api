from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CategoryBase(BaseModel):
    slug: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-z0-9-]+$")
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None


class CategoryRead(CategoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class ItemBase(BaseModel):
    sku: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    price: float = Field(..., ge=0)
    category_id: int | None = None


class ItemCreate(ItemBase):
    pass


class ItemUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    price: float | None = Field(None, ge=0)
    category_id: int | None = None


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    description: str | None
    price: float
    category_id: int | None
    created_at: datetime
    updated_at: datetime

    @model_validator(mode="before")
    @classmethod
    def map_price_cents(cls, data):
        if isinstance(data, dict):
            if "price_cents" in data and "price" not in data:
                data = {**data, "price": data["price_cents"] / 100.0}
            return data
        if hasattr(data, "price_cents"):
            return {
                "id": data.id,
                "sku": data.sku,
                "name": data.name,
                "description": data.description,
                "price": data.price_cents / 100.0,
                "category_id": data.category_id,
                "created_at": data.created_at,
                "updated_at": data.updated_at,
            }
        return data


class PaginatedItems(BaseModel):
    items: list[ItemRead]
    total: int
    limit: int
    offset: int


class PaginatedCategories(BaseModel):
    categories: list[CategoryRead]
    total: int
    limit: int
    offset: int


class Message(BaseModel):
    detail: str