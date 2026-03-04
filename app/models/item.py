from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class ItemBaseSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: float = Field(..., gt=0.0, description="The price must be greater than zero")

class ItemCreate(ItemBaseSchema):
    pass

class ItemUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: Optional[float] = Field(None, gt=0.0)

class ItemResponse(ItemBaseSchema):
    id: str

    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "id": "64d23dfcbb4b3d8f3ec12345",
                "name": "Mechanical Keyboard",
                "description": "Tactile switches with RGB lighting",
                "price": 120.50
            }
        }
    )

def item_helper(item: dict) -> dict:
    """Helper to convert MongoDB stored doc to Pydantic-compatible dict"""
    return {
        "id": str(item["_id"]),
        "name": item["name"],
        "description": item.get("description"),
        "price": item["price"],
    }
