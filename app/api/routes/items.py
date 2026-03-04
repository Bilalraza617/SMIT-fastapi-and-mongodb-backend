from fastapi import APIRouter, Body, HTTPException, status
from typing import List
from bson.objectid import ObjectId

from app.models.item import ItemCreate, ItemUpdate, ItemResponse, item_helper
from app.db.mongodb import get_collection

router = APIRouter()
COLLECTION_NAME = "items"

@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(item: ItemCreate = Body(...)):
    """Create a new item in the database"""
    item_collection = get_collection(COLLECTION_NAME)
    item_dict = item.model_dump()
    new_item = await item_collection.insert_one(item_dict)
    
    created_item = await item_collection.find_one({"_id": new_item.inserted_id})
    if not created_item:
        raise HTTPException(status_code=500, detail="Failed to create item")
        
    return item_helper(created_item)


@router.get("/", response_model=List[ItemResponse])
async def get_items():
    """Retrieve all items from the database"""
    item_collection = get_collection(COLLECTION_NAME)
    items = []
    async for item in item_collection.find():
        items.append(item_helper(item))
    return items


@router.get("/{id}", response_model=ItemResponse)
async def get_item(id: str):
    """Get a single item by its ID"""
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")
        
    item_collection = get_collection(COLLECTION_NAME)
    item = await item_collection.find_one({"_id": ObjectId(id)})
    
    if item is not None:
        return item_helper(item)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Item with ID {id} not found")


@router.put("/{id}", response_model=ItemResponse)
async def update_item(id: str, req: ItemUpdate = Body(...)):
    """Update an item by its ID"""
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")
        
    item_collection = get_collection(COLLECTION_NAME)
    
    # Exclude unset fields (only update provided fields)
    req_dict = {k: v for k, v in req.model_dump(exclude_unset=True).items() if v is not None}
    
    if len(req_dict) >= 1:
        update_result = await item_collection.update_one(
            {"_id": ObjectId(id)}, {"$set": req_dict}
        )
        
        if update_result.modified_count == 1:
            updated_item = await item_collection.find_one({"_id": ObjectId(id)})
            if updated_item is not None:
                return item_helper(updated_item)
                
    # Document didn't change (perhaps no new values), just return existing
    existing_item = await item_collection.find_one({"_id": ObjectId(id)})
    if existing_item is not None:
        return item_helper(existing_item)
        
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Item with ID {id} not found")


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(id: str):
    """Delete an item by its ID"""
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")
        
    item_collection = get_collection(COLLECTION_NAME)
    delete_result = await item_collection.delete_one({"_id": ObjectId(id)})
    
    if delete_result.deleted_count == 1:
        return None  # HTTP 204 does not return content
        
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Item with ID {id} not found")
