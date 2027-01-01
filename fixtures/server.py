import os
import subprocess
import sys
import time

import pytest
import requests

from config import settings


def _alive():
    try:
        return requests.get(settings.BASE_URL + "/api/health", timeout=1).ok
    except requests.RequestException:
        return False


@pytest.fixture(scope="session")
def server():
    """Bật EduLend ở chế độ kiểm thử một lần cho cả lượt chạy, xong thì tắt."""
    if _alive():
        pytest.exit(f"{settings.BASE_URL} đang có chương trình khác chạy. Hãy tắt đi rồi chạy lại.", 3)
    env = {**os.environ, "EDU_TEST_MODE": "1", "PORT": settings.BASE_URL.rsplit(":", 1)[1]}
    proc = subprocess.Popen([sys.executable, "-m", "app.server"], cwd=settings.ROOT, env=env)
    for _ in range(100):
        if _alive():
            break
        time.sleep(0.1)
    else:
        proc.kill()
        pytest.exit("EduLend không khởi động được", 3)
    yield settings.BASE_URL
    proc.terminate()
    proc.wait()


@pytest.fixture
def fresh(server):
    """Mỗi test bắt đầu từ dữ liệu gốc nên thứ tự chạy không ảnh hưởng kết quả."""
    assert requests.post(server + "/api/test/reset", timeout=settings.TIMEOUT).ok
    return server
