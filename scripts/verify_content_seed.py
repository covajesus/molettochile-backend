from app.db.models import Setting
from app.db.seed import seed_settings
from app.db.session import SessionLocal
import json
import urllib.request

s = SessionLocal()
seed_settings(s)
print("keys", sorted(r.key for r in s.query(Setting).all()))
s.close()

collections = json.loads(urllib.request.urlopen("http://127.0.0.1:9894/api/v1/catalog/collections").read())
print("collections", [i["slug"] for i in collections["items"]])
settings = json.loads(urllib.request.urlopen("http://127.0.0.1:9894/api/v1/settings").read())
print("settings", sorted(i["key"] for i in settings["items"]))
