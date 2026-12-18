# app/services/pharmacy_service.py

from uuid import UUID

from ..core.exceptions import (
    NotFoundException,
    ValidationException,
)

from ..repositories.pharmacy_repository import PharmacyRepository
from ..schemas.pharmacy import (
    DispenseMedicineRequest,
    MedicineCreate,
    MedicineUpdate,
    StockUpdate,
)

class PharmacyService:
    def __init__(self, repository: PharmacyRepository):
        self.repository = repository

    @staticmethod
    def _validate_pagination(page: int, size: int) -> None:
        if page < 1:
            raise ValidationException("Page must be greater than or equal to 1.")
        if size < 1:
            raise ValidationException("Page size must be greater than or equal to 1.")

    @staticmethod
    def _validate_quantity(quantity: int, field_name: str = "Quantity") -> None:
        if quantity is None:
            raise ValidationException(f"{field_name} is required.")
        if quantity < 0:
            raise ValidationException(f"{field_name} cannot be negative.")

    async def create_medicine(
        self,
        payload: MedicineCreate,
    ):
        name = payload.name.strip()
        if not name:
            raise ValidationException("Medicine name is required.")

        payload.name = name

        self._validate_quantity(payload.quantity, "Initial quantity")
        self._validate_quantity(payload.minimum_stock, "Minimum stock")

        if payload.minimum_stock > payload.quantity:
            raise ValidationException(
                "Minimum stock cannot be greater than the initial quantity."
            )

        medicine = self.repository.get_by_name(name)

        if medicine:
            raise ValidationException("Medicine already exists.")

        return self.repository.create(payload)

    async def get_medicines(
        self,
        *,
        page: int,
        size: int,
        search: str | None = None,
        category: str | None = None,
        low_stock: bool | None = None,
    ):
        self._validate_pagination(page, size)

        if search is not None:
            search = search.strip() or None

        return self.repository.get_all(
            page=page,
            size=size,
            search=search,
            category=category,
            low_stock=low_stock,
        )

    async def get_medicine(
        self,
        medicine_id: UUID,
    ):
        medicine = self.repository.get_by_id(medicine_id)

        if medicine is None:
            raise NotFoundException("Medicine not found.")

        return medicine

    async def update_medicine(
        self,
        medicine_id: UUID,
        payload: MedicineUpdate,
    ):
        medicine = self.repository.get_by_id(medicine_id)

        if medicine is None:
            raise NotFoundException("Medicine not found.")

        name = getattr(payload, "name", None)
        if name is not None:
            name = name.strip()
            if not name:
                raise ValidationException("Medicine name is required.")
            payload.name = name

            existing = self.repository.get_by_name(name)
            if existing is not None and getattr(existing, "id", None) != medicine_id:
                raise ValidationException("Medicine already exists.")

        quantity = getattr(payload, "quantity", None)
        minimum_stock = getattr(payload, "minimum_stock", None)

        if quantity is not None:
            self._validate_quantity(quantity, "Quantity")
        if minimum_stock is not None:
            self._validate_quantity(minimum_stock, "Minimum stock")

        effective_quantity = quantity if quantity is not None else medicine.quantity
        effective_minimum = (
            minimum_stock if minimum_stock is not None else medicine.minimum_stock
        )
        if effective_minimum > effective_quantity:
            raise ValidationException(
                "Minimum stock cannot be greater than the current quantity."
            )

        return self.repository.update(medicine, payload)

    async def update_stock(
        self,
        medicine_id: UUID,
        payload: StockUpdate,
    ):
        medicine = self.repository.get_by_id(medicine_id)

        if medicine is None:
            raise NotFoundException("Medicine not found.")

        self._validate_quantity(payload.quantity, "Stock quantity")

        return self.repository.update_stock(
            medicine,
            payload.quantity,
        )

    async def delete_medicine(
        self,
        medicine_id: UUID,
    ):
        medicine = self.repository.get_by_id(medicine_id)

        if medicine is None:
            raise NotFoundException("Medicine not found.")

        if medicine.quantity > 0:
            raise ValidationException(
                "Medicine cannot be deleted while it has stock remaining."
            )

        self.repository.delete(medicine)

    async def dispense_medicine(
        self,
        payload: DispenseMedicineRequest,
    ):
        if payload.quantity is None or payload.quantity <= 0:
            raise ValidationException("Dispense quantity must be greater than zero.")

        medicine = self.repository.get_by_id(payload.medicine_id)

        if medicine is None:
            raise NotFoundException("Medicine not found.")

        if medicine.is_expired:
            raise ValidationException("Medicine has expired.")

        if medicine.quantity < payload.quantity:
            raise ValidationException(
                f"Insufficient stock. Available: {medicine.quantity}."
            )

        dispensed = self.repository.dispense(
            medicine,
            payload,
        )

        if medicine.quantity <= medicine.minimum_stock:
            # Future enhancement:
            # NotificationService.send_low_stock_alert(medicine)
            pass

        return dispensed

    async def inventory_report(self):
        return self.repository.inventory_report()

    async def low_stock_medicines(self):
        return self.repository.low_stock_medicines()

    async def expiring_medicines(
        self,
        days: int,
    ):
        if days is None or days < 0:
            raise ValidationException("Days until expiry cannot be negative.")
        return self.repository.expiring_medicines(days)

    async def dispensing_history(
        self,
        page: int,
        size: int,
    ):
        self._validate_pagination(page, size)
        return self.repository.dispensing_history(
            page,
            size,
        )