from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Slide


class SlideRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_public(self, placement: str | None = None) -> list[Slide]:
        stmt = select(Slide).where(Slide.active.is_(True)).order_by(Slide.sort_order.asc(), Slide.id.asc())
        if placement:
            stmt = stmt.where(Slide.placement == placement)
        return list(self.session.scalars(stmt))

    def list_all(self) -> list[Slide]:
        return list(
            self.session.scalars(select(Slide).order_by(Slide.sort_order.asc(), Slide.id.asc()))
        )

    def get(self, slide_id: int) -> Slide | None:
        return self.session.get(Slide, slide_id)

    def save(self, slide: Slide) -> Slide:
        self.session.add(slide)
        self.session.flush()
        return slide

    def delete(self, slide: Slide) -> None:
        self.session.delete(slide)
        self.session.flush()


def slide_to_dict(slide: Slide) -> dict:
    return {
        "id": slide.id,
        "sort_order": slide.sort_order,
        "placement": slide.placement,
        "title": slide.title,
        "text": slide.text,
        "cta_label": slide.cta_label,
        "cta_to": slide.cta_to,
        "image": slide.image,
        "image_tablet": slide.image_tablet,
        "image_mobile": slide.image_mobile,
        "active": slide.active,
    }
