from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import category_service, current_admin
from app.services.category_service import CategoryService

router = APIRouter(tags=["categories"])


class CategoryBody(BaseModel):
    slug: str | None = None
    name: str | None = None
    line: str | None = None
    image: str | None = None
    sort_order: int | None = None
    active: bool | None = None


class SubcategoryBody(BaseModel):
    slug: str | None = None
    name: str | None = None
    shop_slug: str | None = None
    sort_order: int | None = None
    active: bool | None = None
    category_id: int | None = None


@router.get("/catalog/categories")
def list_public_categories(service: CategoryService = Depends(category_service)):
    return {"items": service.list_public()}


@router.get("/admin/categories")
def list_admin_categories(
    _: dict = Depends(current_admin),
    service: CategoryService = Depends(category_service),
):
    return {"items": service.list_admin()}


@router.post("/admin/categories")
def create_category(
    body: CategoryBody,
    _: dict = Depends(current_admin),
    service: CategoryService = Depends(category_service),
):
    try:
        return service.create_category(body.model_dump(exclude_unset=True))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/admin/categories/{category_id}")
def patch_category(
    category_id: int,
    body: CategoryBody,
    _: dict = Depends(current_admin),
    service: CategoryService = Depends(category_service),
):
    try:
        return service.update_category(category_id, body.model_dump(exclude_unset=True))
    except KeyError:
        raise HTTPException(status_code=404, detail="categoría no encontrada") from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/admin/categories/{category_id}")
def delete_category(
    category_id: int,
    _: dict = Depends(current_admin),
    service: CategoryService = Depends(category_service),
):
    try:
        return service.delete_category(category_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="categoría no encontrada") from None


@router.post("/admin/categories/{category_id}/subcategories")
def create_subcategory(
    category_id: int,
    body: SubcategoryBody,
    _: dict = Depends(current_admin),
    service: CategoryService = Depends(category_service),
):
    try:
        return service.create_subcategory(category_id, body.model_dump(exclude_unset=True))
    except KeyError:
        raise HTTPException(status_code=404, detail="categoría no encontrada") from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/admin/subcategories/{sub_id}")
def patch_subcategory(
    sub_id: int,
    body: SubcategoryBody,
    _: dict = Depends(current_admin),
    service: CategoryService = Depends(category_service),
):
    try:
        return service.update_subcategory(sub_id, body.model_dump(exclude_unset=True))
    except KeyError:
        raise HTTPException(status_code=404, detail="subcategoría no encontrada") from None


@router.delete("/admin/subcategories/{sub_id}")
def delete_subcategory(
    sub_id: int,
    _: dict = Depends(current_admin),
    service: CategoryService = Depends(category_service),
):
    try:
        return service.delete_subcategory(sub_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="subcategoría no encontrada") from None
