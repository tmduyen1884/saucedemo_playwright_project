import json
import os
import sys
import time
from pathlib import Path
import pytest
from playwright.sync_api import Page, Browser, Playwright
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage

# Đảm bảo đường dẫn thư mục gốc dự án nằm trong sys.path để import dễ dàng
PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

STATE_FILE = PROJECT_ROOT / "data" / "state.json"


@pytest.fixture(scope="session")
def test_data():
    """Fixture tải dữ liệu kiểm thử từ file test_data.json."""
    data_file_path = PROJECT_ROOT / "data" / "test_data.json"
    with open(data_file_path, "r", encoding="utf-8") as file:
        return json.load(file)


# -------------------------------------------------------------
# GIẢ LẬP THIẾT BỊ DI ĐỘNG (Mobile Device Emulation - iPhone 14 Pro Max)
# Sử dụng trực tiếp fixture browser & playwright của pytest-playwright
# để tránh xung đột Asyncio Loop trên CI/CD (GitHub Actions)
# -------------------------------------------------------------
@pytest.fixture(scope="function")
def page_context(browser: Browser, playwright: Playwright):
    # 1. Gọi bộ cấu hình của thiết bị di động (iPhone 14 Pro Max)
    iphone_config = playwright.devices["iPhone 14 Pro Max"]

    # 2. Tạo context với cấu hình iPhone và Dark Mode
    context = browser.new_context(
        **iphone_config,
        color_scheme="dark"
    )

    page = context.new_page()
    page.goto("https://www.saucedemo.com/")

    yield page

    context.close()


@pytest.fixture
def login_page(page_context):
    return LoginPage(page_context)


@pytest.fixture
def inventory_page(page_context):
    return InventoryPage(page_context)


# -------------------------------------------------------------
# CÁC FIXTURES TÁI SỬ DỤNG PHIÊN ĐĂNG NHẬP (state.json)
# -------------------------------------------------------------
def _state_is_stale(min_remaining_seconds: int = 300) -> bool:
    """True nếu state.json chưa có, không đọc được, hoặc có cookie sắp/đã hết hạn."""
    if not STATE_FILE.exists():
        return True
    try:
        cookies = json.loads(STATE_FILE.read_text(encoding="utf-8")).get("cookies", [])
    except (OSError, ValueError):
        return True
    if not cookies:
        return True
    now = time.time()
    # expires == -1 là session cookie (không có hạn cụ thể)
    return any(0 < c.get("expires", -1) < now + min_remaining_seconds for c in cookies)


@pytest.fixture(scope="session")
def auth_state(browser: Browser, test_data):
    """Đảm bảo data/state.json còn hiệu lực; thiếu hoặc cookie hết hạn thì đăng nhập 1 lần để tạo lại.

    Nhờ vậy test dùng session đăng nhập không phụ thuộc thứ tự chạy test_setup.py
    (state.json bị .gitignore nên trên CI file này chưa tồn tại).
    """
    if _state_is_stale():
        user = test_data["valid_user"]
        context = browser.new_context()
        page = context.new_page()
        page.goto("https://www.saucedemo.com/")
        LoginPage(page).login(user["username"], user["password"])
        page.wait_for_url("**/inventory.html")
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        context.storage_state(path=str(STATE_FILE))
        context.close()
    return STATE_FILE


@pytest.fixture
def logged_in_context(browser: Browser, playwright: Playwright, auth_state):
    """Khởi tạo context nạp sẵn session đăng nhập từ data/state.json."""
    iphone_config = playwright.devices["iPhone 14 Pro Max"]

    context = browser.new_context(
        **iphone_config,
        color_scheme="dark",
        storage_state=str(auth_state),
    )
    yield context
    context.close()


@pytest.fixture
def logged_in_page(logged_in_context):
    page = logged_in_context.new_page()
    yield page
    page.close()


@pytest.fixture
def logged_in_inventory_page(logged_in_page):
    logged_in_page.goto("https://www.saucedemo.com/inventory.html")
    return InventoryPage(logged_in_page)
