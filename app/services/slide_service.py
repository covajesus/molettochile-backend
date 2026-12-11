from app.db.models import Slide
from app.repositories.slide_repository import SlideRepository, slide_to_dict


class SlideService:
    def __init__(self, slides: SlideRepository) -> None:
        self.slides = slides

    def list_public(self, placement: str | None = None) -> list[dict]:
        return [slide_to_dict(item) for item in self.slides.list_public(placement)]

    def list_admin(self) -> list[dict]:
        return [slide_to_dict(item) for item in self.slides.list_all()]

    def create(self, data: dict) -> dict:
        slide = Slide(
            sort_order=int(data.get("sort_order") or 0),
            placement=(data.get("placement") or "home").strip(),
            title=(data.get("title") or "").strip(),
            text=(data.get("text") or "").strip(),
            cta_label=(data.get("cta_label") or "").strip(),
            cta_to=(data.get("cta_to") or "").strip(),
            image=(data.get("image") or "").strip(),
            image_tablet=(data.get("image_tablet") or "").strip(),
            image_mobile=(data.get("image_mobile") or "").strip(),
            active=bool(data.get("active", True)),
        )
        self.slides.save(slide)
        return slide_to_dict(slide)

    def update(self, slide_id: int, data: dict) -> dict:
        slide = self.slides.get(slide_id)
        if not slide:
            raise KeyError("slide not found")
        for field in (
            "placement",
            "title",
            "text",
            "cta_label",
            "cta_to",
            "image",
            "image_tablet",
            "image_mobile",
        ):
            if field in data and data[field] is not None:
                setattr(slide, field, str(data[field]).strip())
        if "sort_order" in data and data["sort_order"] is not None:
            slide.sort_order = int(data["sort_order"])
        if "active" in data and data["active"] is not None:
            slide.active = bool(data["active"])
        self.slides.save(slide)
        return slide_to_dict(slide)

    def delete(self, slide_id: int) -> dict:
        slide = self.slides.get(slide_id)
        if not slide:
            raise KeyError("slide not found")
        self.slides.delete(slide)
        return {"ok": True, "id": slide_id}
