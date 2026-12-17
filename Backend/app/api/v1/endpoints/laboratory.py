# Medical Management System
# REST API endpoints
# backend/app/api/v1/endpoints/laboratory.py

# pyright: ignore[reportMissingImports]
# If you see import errors for 'fastapi' or 'pydantic', install them with:
#  pip install fastapi pydantic

from datetime import date
from uuid import UUID, uuid4


from fastapi import APIRouter, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field


router = APIRouter(prefix="/inventory", tags=["Inventory"])


class InventoryItemCreate(BaseModel):
	name: str = Field(min_length=1, max_length=150)
	category: str = Field(min_length=1, max_length=100)
	quantity: int = Field(ge=0)
	unit: str = Field(min_length=1, max_length=30)
	reorder_level: int = Field(default=0, ge=0)
	unit_price: float = Field(ge=0)
	supplier: str | None = Field(default=None, max_length=150)
	expiry_date: date | None = None


class InventoryItem(InventoryItemCreate):
	model_config = ConfigDict(from_attributes=True)

	id: UUID


class InventoryItemUpdate(BaseModel):
	name: str | None = Field(default=None, min_length=1, max_length=150)
	category: str | None = Field(default=None, min_length=1, max_length=100)
	quantity: int | None = Field(default=None, ge=0)
	unit: str | None = Field(default=None, min_length=1, max_length=30)
	reorder_level: int | None = Field(default=None, ge=0)
	unit_price: float | None = Field(default=None, ge=0)
	supplier: str | None = Field(default=None, max_length=150)
	expiry_date: date | None = None


# Replace this process-local store with the application's database repository
# when wiring the router into the production persistence layer.
_inventory: dict[UUID, InventoryItem] = {}


@router.get("/", response_model=list[InventoryItem])
def list_inventory() -> list[InventoryItem]:
	"""List all inventory items."""
	return list(_inventory.values())


@router.post("/", response_model=InventoryItem, status_code=status.HTTP_201_CREATED)
def create_inventory_item(item: InventoryItemCreate) -> InventoryItem:
	"""Add an item to inventory."""
	saved_item = InventoryItem(id=uuid4(), **item.model_dump())
	_inventory[saved_item.id] = saved_item
	return saved_item


@router.get("/{item_id}", response_model=InventoryItem)
def get_inventory_item(item_id: UUID) -> InventoryItem:
	"""Retrieve an inventory item by ID."""
	item = _inventory.get(item_id)
	if item is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found")
	return item


@router.patch("/{item_id}", response_model=InventoryItem)
def update_inventory_item(item_id: UUID, changes: InventoryItemUpdate) -> InventoryItem:
	"""Update the supplied fields of an inventory item."""
	item = _inventory.get(item_id)
	if item is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found")
	updated_item = item.model_copy(update=changes.model_dump(exclude_unset=True))
	_inventory[item_id] = updated_item
	return updated_item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inventory_item(item_id: UUID) -> Response:
	"""Remove an inventory item."""
	if _inventory.pop(item_id, None) is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found")
	return Response(status_code=status.HTTP_204_NO_CONTENT)
