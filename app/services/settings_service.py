import json
from datetime import datetime

from app.db.models import Setting
from app.repositories.settings_repository import SettingsRepository

STORE_SETTING_DEFAULTS: dict[str, dict[str, str]] = {
    "tax_percent": {
        "title": "IVA (%)",
        "lede": "tax",
        "value": "19",
    },
    "payment_gateway_checkout_flex_enabled": {
        "title": "Checkout Flex activo",
        "lede": "payment_gateways",
        "value": "true",
    },
    "payment_gateway_checkout_flex_sandbox": {
        "title": "Checkout Flex sandbox",
        "lede": "payment_gateways",
        "value": "true",
    },
}


def parse_setting_raw(raw: str | None):
    text = raw if raw is not None else ""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def setting_as_bool(raw: str | None, default: bool = False) -> bool:
    parsed = parse_setting_raw(raw)
    if isinstance(parsed, bool):
        return parsed
    if isinstance(parsed, (int, float)):
        return parsed != 0
    if isinstance(parsed, list):
        return default
    normalized = str(parsed if parsed is not None else "").strip().lower()
    if not normalized:
        return default
    return normalized in {"true", "1", "yes", "si", "sí"}


def setting_as_str(raw: str | None, default: str = "") -> str:
    parsed = parse_setting_raw(raw)
    if isinstance(parsed, list):
        return default
    if isinstance(parsed, bool):
        return "true" if parsed else "false"
    if parsed is None:
        return default
    return str(parsed)


class SettingsService:
    def __init__(self, repo: SettingsRepository) -> None:
        self.repo = repo

    def _serialize(self, row: Setting) -> dict:
        parsed = parse_setting_raw(row.value)
        if isinstance(parsed, list):
            sections = parsed
            value = None
        else:
            sections = []
            value = setting_as_str(row.value, "")
        return {
            "key": row.key,
            "title": row.title or "",
            "lede": row.lede or "",
            "group": row.lede or "",
            "sections": sections,
            "value": value,
            "updatedAt": row.updated_at.isoformat() if row.updated_at else None,
        }

    def list_settings(self) -> list[dict]:
        return [self._serialize(item) for item in self.repo.list_all()]

    def get_setting(self, key: str) -> dict:
        row = self.repo.get(key)
        if not row:
            raise KeyError(key)
        return self._serialize(row)

    def ensure_store_defaults(self) -> list[dict]:
        """Crea IVA / Klap si faltan (idempotente)."""
        created: list[dict] = []
        for key, defaults in STORE_SETTING_DEFAULTS.items():
            if self.repo.get(key):
                continue
            row = Setting(
                key=key,
                title=defaults["title"],
                lede=defaults["lede"],
                value=defaults["value"],
            )
            self.repo.upsert(row)
            created.append(self._serialize(row))
        return created

    def update_setting(self, key: str, payload: dict) -> dict:
        row = self.repo.get(key)
        if not row:
            defaults = STORE_SETTING_DEFAULTS.get(key) or {}
            row = Setting(
                key=key,
                title=defaults.get("title") or "",
                lede=defaults.get("lede") or "",
                value=defaults.get("value") or "[]",
            )
        if "title" in payload and payload["title"] is not None:
            row.title = str(payload["title"])
        if "lede" in payload and payload["lede"] is not None:
            row.lede = str(payload["lede"])
        if "value" in payload and payload["value"] is not None:
            raw = payload["value"]
            if isinstance(raw, bool):
                row.value = "true" if raw else "false"
            else:
                row.value = str(raw)
        elif "sections" in payload and payload["sections"] is not None:
            row.value = json.dumps(payload["sections"], ensure_ascii=False)
        row.updated_at = datetime.utcnow()
        self.repo.upsert(row)
        return self._serialize(row)
