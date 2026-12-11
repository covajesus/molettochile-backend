from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.catalog import router as catalog_router
from app.api.v1.categories import router as categories_router
from app.api.v1.checkout import router as checkout_router
from app.api.v1.collections import router as collections_router
from app.api.v1.inventory import router as inventory_router
from app.api.v1.orders import router as orders_router
from app.api.v1.products import router as products_router
from app.api.v1.settings import router as settings_router
from app.api.v1.slides import router as slides_router
from app.api.v1.uploads import router as uploads_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(catalog_router)
api_router.include_router(categories_router)
api_router.include_router(collections_router)
api_router.include_router(checkout_router)
api_router.include_router(products_router)
api_router.include_router(inventory_router)
api_router.include_router(orders_router)
api_router.include_router(settings_router)
api_router.include_router(slides_router)
api_router.include_router(uploads_router)
