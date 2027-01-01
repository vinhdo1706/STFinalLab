"""Evidence storage only; application URL/password remain in config.settings."""
import os
import re
from pathlib import Path
from config import settings


def evidence_path(test_name, label):
    folder = Path(os.getenv("ST_UI_EVIDENCE_DIR", str(settings.ROOT / "reports" / "ui-evidence")))
    folder.mkdir(parents=True, exist_ok=True)
    filename = re.sub(r"[^\w-]+", "_", test_name + "_" + label) + ".png"
    return folder / filename
