# Medical Management System
# Inventory REST API endpoints
# backend/app/api/v1/endpoints/inventory.py

from datetime import date, datetime, timezone
from threading import RLock
from typing import Dict, List, Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, Query, Response, status
from pydantic import BaseModel, Field


router = APIRouter(prefix="/inventory", tags=["inventory"])


class InventoryItemCreate(BaseModel):
	name: str = Field(..., min_length=1, max_length=200)
	sku: str = Field(..., min_length=1, max_length=80)
	quantity: int = Field(0, ge=0)
	unit: str = Field(..., min_length=1, max_length=40)
	low_stock_threshold: int = Field(0, ge=0)
	category: Optional[str] = Field(None, max_length=100)
	location: Optional[str] = Field(None, max_length=200)
	expiry_date: Optional[date] = None


class InventoryItemUpdate(BaseModel):
	name: Optional[str] = Field(None, min_length=1, max_length=200)
	sku: Optional[str] = Field(None, min_length=1, max_length=80)
	quantity: Optional[int] = Field(None, ge=0)
	unit: Optional[str] = Field(None, min_length=1, max_length=40)
	low_stock_threshold: Optional[int] = Field(None, ge=0)
	category: Optional[str] = Field(None, max_length=100)
	location: Optional[str] = Field(None, max_length=200)
	expiry_date: Optional[date] = None


class InventoryItem(InventoryItemCreate):
	id: UUID
	created_at: datetime
	updated_at: datetime


class StockAdjustment(BaseModel):
	quantity_delta: int = Field(..., ne=0)


# Process-local storage keeps this module runnable; replace with the project's
# database repository when integrating persistence.
_items: Dict[UUID, InventoryItem] = {}
_lock = RLock()


def _sku_exists(sku: str, exclude_id: Optional[UUID] = None) -> bool:
	normalized = sku.strip().casefold()
	return any(
		item.id != exclude_id and item.sku.strip().casefold() == normalized
		for item in _items.values()
	)


@router.get("", response_model=List[InventoryItem])
def list_inventory(
	search: Optional[str] = Query(None, min_length=1),
	category: Optional[str] = None,
	low_stock_only: bool = False,
	skip: int = Query(0, ge=0),
	limit: int = Query(100, ge=1, le=500),
):
	"""List inventory, optionally filtering by text, category, or low stock."""
	with _lock:
		items = list(_items.values())
	if search:
		term = search.casefold()
		items = [i for i in items if term in i.name.casefold() or term in i.sku.casefold()]
	if category:
		items = [i for i in items if i.category == category]
	if low_stock_only:
		items = [i for i in items if i.quantity <= i.low_stock_threshold]
	items.sort(key=lambda i: i.name.casefold())
	return items[skip : skip + limit]


@router.post("", response_model=InventoryItem, status_code=status.HTTP_201_CREATED)
def create_inventory_item(payload: InventoryItemCreate):
	with _lock:
		if _sku_exists(payload.sku):
			raise HTTPException(status_code=409, detail="SKU already exists")
		now = datetime.now(timezone.utc)
		item = InventoryItem(
			id=uuid4(), **payload.dict(), created_at=now, updated_at=now
		)
		_items[item.id] = item
		return item


@router.get("/{item_id}", response_model=InventoryItem)
def get_inventory_item(item_id: UUID):
	with _lock:
		item = _items.get(item_id)
	if item is None:
		raise HTTPException(status_code=404, detail="Inventory item not found")
	return item


@router.patch("/{item_id}", response_model=InventoryItem)
def update_inventory_item(item_id: UUID, payload: InventoryItemUpdate):
	with _lock:
		item = _items.get(item_id)
		if item is None:
			raise HTTPException(status_code=404, detail="Inventory item not found")
		changes = payload.dict(exclude_unset=True)
		if "sku" in changes and _sku_exists(changes["sku"], exclude_id=item_id):
			raise HTTPException(status_code=409, detail="SKU already exists")
		updated = item.copy(
			update={**changes, "updated_at": datetime.now(timezone.utc)}
		)
		_items[item_id] = updated
		return updated


@router.post("/{item_id}/adjustments", response_model=InventoryItem)
def adjust_inventory(item_id: UUID, payload: StockAdjustment):
	"""Increase or decrease stock without allowing negative quantities."""
	with _lock:
		item = _items.get(item_id)
		if item is None:
			raise HTTPException(status_code=404, detail="Inventory item not found")
		quantity = item.quantity + payload.quantity_delta
		if quantity < 0:
			raise HTTPException(status_code=400, detail="Stock cannot be negative")
		updated = item.copy(
			update={"quantity": quantity, "updated_at": datetime.now(timezone.utc)}
		)
		_items[item_id] = updated
		return updated


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inventory_item(item_id: UUID):
	with _lock:
		if _items.pop(item_id, None) is None:
			raise HTTPException(status_code=404, detail="Inventory item not found")
	return Response(status_code=status.HTTP_204_NO_CONTENT)
