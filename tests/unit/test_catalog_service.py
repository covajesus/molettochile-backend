from app.repositories.product_repository import ProductRepository
from app.services.catalog_service import CatalogService


def test_list_products_returns_seeded_item(session):
    service = CatalogService(ProductRepository(session))
    items = service.list_products("mujer")
    assert len(items) == 1
    assert items[0]["slug"] == "calcetin-ski-mujer"
    assert items[0]["stock"] == 5


def test_missing_product_raises(session):
    service = CatalogService(ProductRepository(session))
    try:
        service.get_product("no-existe")
        assert False
    except KeyError:
        assert True
