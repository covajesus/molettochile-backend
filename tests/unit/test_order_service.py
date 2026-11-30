from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.services.inventory_service import InventoryError, InventoryService
from app.services.order_service import OrderService


def make_service(session):
    products = ProductRepository(session)
    return OrderService(OrderRepository(session), InventoryService(products))


def test_place_order_reserves_stock(session):
    service = make_service(session)
    order = service.place(
        {
            "name": "Ana",
            "email": "ana@moletto.cl",
            "items": [
                {
                    "productId": "mu-16",
                    "name": "Calcetín ski",
                    "size": "35-41",
                    "color": "Rosa",
                    "qty": 2,
                    "price": 8990,
                }
            ],
        }
    )
    assert order["total"] == 17980
    remaining = InventoryService(ProductRepository(session)).list_stock("mu-16")
    assert remaining[0]["quantity"] == 3


def test_place_order_without_stock(session):
    service = make_service(session)
    try:
        service.place(
            {
                "name": "Ana",
                "email": "ana@moletto.cl",
                "items": [
                    {
                        "productId": "mu-16",
                        "name": "Calcetín ski",
                        "size": "35-41",
                        "color": "Rosa",
                        "qty": 9,
                        "price": 8990,
                    }
                ],
            }
        )
        assert False
    except InventoryError:
        assert True
