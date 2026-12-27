import json
from pathlib import Path

_cfg = json.loads((Path(__file__).parent.parent / "config.json").read_text(encoding="utf-8"))

BUSINESS_NAME = _cfg["business_name"]
INSTAGRAM_ID = _cfg["instagram_id"]
UNKNOWN_REPLY = _cfg.get("unknown_reply", "Bu konuda bilgim yok, lütfen işletmeyle iletişime geçin.")