from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db.session import get_session
from app.repositories.category_repository import CategoryRepository
from app.repositories.checkout_repository import CheckoutRepository
from app.repositories.collection_repository import CollectionRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.settings_repository import SettingsRepository
from app.repositories.slide_repository import SlideRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.catalog_service import CatalogService
from app.services.category_service import CategoryService
from app.services.checkout_service import CheckoutService
from app.services.collection_service import CollectionService
from app.services.inventory_service import InventoryService
from app.services.order_service import OrderService
from app.services.settings_service import SettingsService
from app.services.slide_service import SlideService

bearer = HTTPBearer(auto_error=False)


def catalog_service(session: Session = Depends(get_session)) -> CatalogService:
    return CatalogService(ProductRepository(session))


def slide_service(session: Session = Depends(get_session)) -> SlideService:
    return SlideService(SlideRepository(session))


def category_service(session: Session = Depends(get_session)) -> CategoryService:
    return CategoryService(CategoryRepository(session))


def collection_service(session: Session = Depends(get_session)) -> CollectionService:
    return CollectionService(CollectionRepository(session))


def inventory_service(session: Session = Depends(get_session)) -> InventoryService:
    return InventoryService(ProductRepository(session))


def order_service(session: Session = Depends(get_session)) -> OrderService:
    products = ProductRepository(session)
    return OrderService(OrderRepository(session), InventoryService(products))


def checkout_service(session: Session = Depends(get_session)) -> CheckoutService:
    products = ProductRepository(session)
    return CheckoutService(
        checkouts=CheckoutRepository(session),
        orders=OrderRepository(session),
        inventory=InventoryService(products),
        products=products,
        settings_repo=SettingsRepository(session),
    )


def auth_service(session: Session = Depends(get_session)) -> AuthService:
    return AuthService(UserRepository(session))


def settings_service(session: Session = Depends(get_session)) -> SettingsService:
    return SettingsService(SettingsRepository(session))


def current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict:
    if not credentials:
        raise HTTPException(status_code=401, detail="missing token")
    try:
        payload = decode_token(credentials.credentials)
    except ValueError:
        raise HTTPException(status_code=401, detail="invalid token") from None
    if payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="admin only")
    return payload
