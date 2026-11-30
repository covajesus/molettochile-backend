from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Setting


class SettingsRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self) -> list[Setting]:
        return list(self.session.scalars(select(Setting).order_by(Setting.key)))

    def get(self, key: str) -> Setting | None:
        return self.session.get(Setting, key)

    def upsert(self, setting: Setting) -> Setting:
        self.session.add(setting)
        self.session.flush()
        return setting
