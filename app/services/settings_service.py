import json
from datetime import datetime

from app.db.models import Setting
from app.repositories.settings_repository import SettingsRepository


class SettingsService:
    def __init__(self, repo: SettingsRepository) -> None:
        self.repo = repo

    def _serialize(self, row: Setting) -> dict:
        try:
            sections = json.loads(row.value or "[]")
        except json.JSONDecodeError:
            sections = []
        return {
            "key": row.key,
            "title": row.title or "",
            "lede": row.lede or "",
            "sections": sections if isinstance(sections, list) else [],
            "updatedAt": row.updated_at.isoformat() if row.updated_at else None,
        }

    def list_settings(self) -> list[dict]:
        return [self._serialize(item) for item in self.repo.list_all()]

    def get_setting(self, key: str) -> dict:
        row = self.repo.get(key)
        if not row:
            raise KeyError(key)
        return self._serialize(row)

    def update_setting(self, key: str, payload: dict) -> dict:
        row = self.repo.get(key)
        if not row:
            row = Setting(key=key, title="", lede="", value="[]")
        if "title" in payload and payload["title"] is not None:
            row.title = str(payload["title"])
        if "lede" in payload and payload["lede"] is not None:
            row.lede = str(payload["lede"])
        if "sections" in payload and payload["sections"] is not None:
            row.value = json.dumps(payload["sections"], ensure_ascii=False)
        row.updated_at = datetime.utcnow()
        self.repo.upsert(row)
        return self._serialize(row)
