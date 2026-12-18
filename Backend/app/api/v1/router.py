# Medical Management System
# REST API endpoints 
# backend/app/services/router.py 

from fastapi import APIRouter

# Authentication
from .endpoints import auth

# Business modules
from .endpoints import patients
from .endpoints import doctors
from .endpoints import appointments
from .endpoints import medical_records
from .endpoints import prescriptions
from .endpoints import pharmacy
from .endpoints import inventory
from .endpoints import laboratory
from .endpoints import billing
from .endpoints import payments
from .endpoints import reports
from .endpoints import users
from .endpoints import settings

# -----------------------------
#        Main API Router
# -----------------------------
api_router = APIRouter()

# -----------------------------
#     Authentication Routes
# -----------------------------
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

# -----------------------------
#       Patients Routes
# -----------------------------
api_router.include_router(
    patients.router,
    prefix="/patients",
    tags=["Patients"]
)

# -----------------------------
#        Doctors Routes
# -----------------------------
api_router.include_router(
    doctors.router,
    prefix="/doctors",
    tags=["Doctors"]
)

# -----------------------------
#     Appointments Routes
# -----------------------------
api_router.include_router(
    appointments.router,
    prefix="/appointments",
    tags=["Appointments"]
)

# -------------------------------
#      Medical Records Routes
# -------------------------------
api_router.include_router(
    medical_records.router,
    prefix="/medical-records",
    tags=["Medical Records"]
)

# -------------------------------
#      Prescriptions Routes
# -------------------------------
api_router.include_router(
    prescriptions.router,
    prefix="/prescriptions",
    tags=["Prescriptions"]
)

# --------------------------------
#         Pharmacy Routes
# --------------------------------
api_router.include_router(
    pharmacy.router,
    prefix="/pharmacy",
    tags=["Pharmacy"]
)

# --------------------------------
#         Inventory Routes
# --------------------------------
api_router.include_router(
    inventory.router,
    prefix="/inventory",
    tags=["Inventory"]
)


# --------------------------------
#        Laboratory Routes
# --------------------------------
api_router.include_router(
    laboratory.router,
    prefix="/laboratory",
    tags=["Laboratory"]
)

# --------------------------------
#        Billing Routes
# --------------------------------
api_router.include_router(
    billing.router,
    prefix="/billing",
    tags=["Billing"]
)

# --------------------------------
#         Payments Routes
# --------------------------------
api_router.include_router(
    payments.router,
    prefix="/payments",
    tags=["Payments"]
)

# --------------------------------
#         Reports Routes
# --------------------------------
api_router.include_router(
    reports.router,
    prefix="/reports",
    tags=["Reports"]
)

# ---------------------------------
#          Users Routes
# ---------------------------------
api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"]
)

# ---------------------------------
#          Settings Routes
# ---------------------------------
api_router.include_router(
    settings.router,
    prefix="/settings",
    tags=["Settings"]
)
