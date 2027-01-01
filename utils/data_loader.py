import json

import pytest

from config.settings import ROOT


def load_cases(filename):
    """Mỗi phần tử trong file JSON thành một ca test có tên."""
    cases = json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))
    return [pytest.param(c, id=c["name"]) for c in cases]
