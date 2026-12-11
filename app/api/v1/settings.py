from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.api.deps import current_admin, settings_service
from app.services.settings_service import SettingsService

router = APIRouter(tags=["settings"])


class SettingPatch(BaseModel):
    title: str | None = None
    lede: str | None = None
    sections: list[dict] | None = Field(default=None)
    value: str | bool | int | float | None = None


@router.get("/settings")
def list_settings(service: SettingsService = Depends(settings_service)):
    service.ensure_store_defaults()
    return {"items": service.list_settings()}


@router.get("/settings/{key}")
def get_setting(key: str, service: SettingsService = Depends(settings_service)):
    try:
        return service.get_setting(key)
    except KeyError:
        raise HTTPException(status_code=404, detail="setting no encontrado") from None


@router.put("/admin/settings/{key}")
def put_setting(
    key: str,
    body: SettingPatch,
    _: dict = Depends(current_admin),
    service: SettingsService = Depends(settings_service),
):
    return service.update_setting(key, body.model_dump(exclude_unset=True))
