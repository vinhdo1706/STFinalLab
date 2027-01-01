"""Cố ý làm hỏng bản sao của ứng dụng để kiểm tra bộ unit test có phát hiện không.

    python -m utils.mutants
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from config.settings import ROOT

MUTANTS = [  # (tên, file trong app/, đoạn code gốc, đoạn code bị làm hỏng)
    ("M1 mượn được 4 thiết bị một phiếu", "rules.py", "MAX_QUANTITY = 3", "MAX_QUANTITY = 4"),
    ("M2 bỏ trần phí cả phiếu", "rules.py", "min(late_days * LATE_PRICE[level] * quantity, MAX_LATE_FEE)", "late_days * LATE_PRICE[level] * quantity"),
    ("M3 tìm tên phân biệt hoa thường", "rules.py", "keyword.strip().casefold() in name.casefold()", "keyword.strip() in name"),
    ("M4 từ chối đúng 3 thiết bị", "service.py", "held + data[\"quantity\"] > MAX_ITEMS", "held + data[\"quantity\"] >= MAX_ITEMS"),
    ("M5 giữ tồn phiếu đã từ chối", "service.py", 'x["status"] in ("REQUESTED", "APPROVED", "BORROWED")', 'x["status"] not in ("CANCELLED", "RETURNED")'),
    ("M6 chấp nhận Unicode không hợp lệ", "rules.py", 'purpose.encode("utf-8")', 'purpose.encode("utf-8", errors="surrogatepass")'),
]


def killed(file, old, new):
    """True nếu unit test đỏ trên bản bị làm hỏng."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "edulend"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".venv", ".git", "reports", "__pycache__"))
        target = copy / "app" / file
        source = target.read_text(encoding="utf-8")
        assert source.count(old) == 1, f"Không tìm thấy đúng một chỗ: {old}"
        target.write_text(source.replace(old, new), encoding="utf-8")
        done = subprocess.run([sys.executable, "-m", "pytest", "tests/unit", "-q", "-x", "-p", "no:cacheprovider"],
                              cwd=copy, capture_output=True)
        if done.returncode not in (0, 1):
            raise RuntimeError(done.stdout.decode(errors="replace"))
        return done.returncode == 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if killed("rules.py", "MAX_QUANTITY = 3", "MAX_QUANTITY = 3 "):      # bản chưa bị làm hỏng
        sys.exit("Unit test đang đỏ. Sửa cho xanh hết rồi mới chạy mutant.")
    alive = 0
    for name, *change in MUTANTS:
        ok = killed(*change)
        alive += not ok
        print(f"{'KILLED  ' if ok else 'SURVIVED'}  {name}")
    print(f"Phát hiện {len(MUTANTS) - alive}/{len(MUTANTS)} mutant")
