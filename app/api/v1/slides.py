from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import current_admin, slide_service
from app.services.slide_service import SlideService

router = APIRouter(tags=["slides"])


class SlideBody(BaseModel):
    sort_order: int | None = None
    placement: str | None = None
    title: str | None = None
    text: str | None = None
    cta_label: str | None = None
    cta_to: str | None = None
    image: str | None = None
    image_tablet: str | None = None
    image_mobile: str | None = None
    active: bool | None = None


@router.get("/catalog/slides")
def list_public_slides(
    placement: str | None = "home",
    service: SlideService = Depends(slide_service),
):
    return {"items": service.list_public(placement)}


@router.get("/admin/slides")
def list_admin_slides(
    _: dict = Depends(current_admin),
    service: SlideService = Depends(slide_service),
):
    return {"items": service.list_admin()}


@router.post("/admin/slides")
def create_slide(
    body: SlideBody,
    _: dict = Depends(current_admin),
    service: SlideService = Depends(slide_service),
):
    return service.create(body.model_dump(exclude_unset=True))


@router.patch("/admin/slides/{slide_id}")
def patch_slide(
    slide_id: int,
    body: SlideBody,
    _: dict = Depends(current_admin),
    service: SlideService = Depends(slide_service),
):
    try:
        return service.update(slide_id, body.model_dump(exclude_unset=True))
    except KeyError:
        raise HTTPException(status_code=404, detail="slide no encontrado") from None


@router.put("/admin/slides/{slide_id}")
def put_slide(
    slide_id: int,
    body: SlideBody,
    _: dict = Depends(current_admin),
    service: SlideService = Depends(slide_service),
):
    return patch_slide(slide_id, body, _, service)


@router.delete("/admin/slides/{slide_id}")
def delete_slide(
    slide_id: int,
    _: dict = Depends(current_admin),
    service: SlideService = Depends(slide_service),
):
    try:
        return service.delete(slide_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="slide no encontrado") from None
