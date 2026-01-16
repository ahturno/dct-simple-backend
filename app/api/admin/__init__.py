from fastapi import APIRouter
#
# from .category import router as category_router
# from .product import router as product_router
#
# ----------------------------
# Main admin router: /admin
# ----------------------------
admin_router = APIRouter()
#
# # Include sub-router
# admin_router.include_router(category_router)
# admin_router.include_router(product_router)
import pkgutil
import importlib

for _, module_name, _ in pkgutil.iter_modules(__path__):
    if module_name.startswith("_"):
        continue  # skip private/internal modules

    # Import the module dynamically
    module = importlib.import_module(f"{__name__}.{module_name}")
    # Include router if it exists
    router = getattr(module, "router", None)
    if router and isinstance(router, APIRouter):
        admin_router.include_router(router)