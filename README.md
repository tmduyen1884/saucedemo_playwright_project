# SauceDemo Playwright Automation Framework

![Playwright Automated Tests CI/CD](https://github.com/tmduyen1884/saucedemo_playwright_project/actions/workflows/playwright.yml/badge.svg)

Framework automation test viết bằng **Playwright** và **Pytest** (Python), kiểm thử website demo [SauceDemo](https://www.saucedemo.com/). Dự án áp dụng **Page Object Model (POM)** cho UI test, kết hợp **API test**, **network mocking** (mock request) và các kịch bản UI nâng cao. Test report xuất bằng **Allure**, pipeline **CI/CD** chạy tự động trên **GitHub Actions**.

## Tech Stack

- Python, Pytest, Playwright (sync API), `pytest-playwright`
- `allure-pytest` (test report)
- GitHub Actions (CI/CD)

Toàn bộ dependency được pin version trong `requirements.txt`. CI chạy trên Python 3.11.

## Phạm vi kiểm thử (Test Coverage)

Tổng cộng **19 test case**, chia theo file:

| File | Phạm vi |
|---|---|
| `tests/test_login.py` | Login thành công, login với tài khoản bị khóa (locked-out user), **data-driven testing** cho 5 negative test case (đọc từ JSON), logout |
| `tests/test_api.py` | API test cho 4 method GET / POST / PUT / DELETE trên `jsonplaceholder.typicode.com`, dùng Playwright `APIRequestContext`; assert status code và response body |
| `tests/test_mock_network.py` | Mock request: dùng `page.route()` để abort request ảnh, assert trang Inventory vẫn render đủ 6 sản phẩm |
| `tests/test_complex_ui.py` | Kịch bản UI nâng cao trên `the-internet.herokuapp.com`: xử lý popup / tab mới, dialog JS (confirm, prompt), upload / download file, thao tác trong iframe |
| `tests/test_inventory_session.py` | Tái sử dụng session (session reuse) từ storage state: vào thẳng trang Inventory, bỏ qua bước login, assert title và 6 sản phẩm |
| `tests/test_setup.py` | Login một lần và lưu storage state vào `data/state.json` |

Một số điểm kỹ thuật khác:

- UI test login chạy trên **device emulation** iPhone 14 Pro Max ở **dark mode** (xem fixture `page_context` trong `conftest.py`).
- Các method trong Page Object gắn `@allure.step`, nên mỗi thao tác hiển thị thành một step trong test report.
- Nhóm fixture dùng session có sẵn (`logged_in_context`, `logged_in_page`, `logged_in_inventory_page`) nạp storage state từ `data/state.json`. Fixture `auth_state` (scope `session`) tự login một lần để tạo file này nếu chưa có hoặc cookie sắp hết hạn (cookie của SauceDemo sống ngắn), nên các test không phụ thuộc thứ tự chạy của `test_setup.py`. File `state.json` nằm trong `.gitignore` (chứa dữ liệu session), vì vậy sau khi clone hoặc trên CI, file chỉ xuất hiện sau khi được sinh ra.

## Cấu trúc dự án (Project Structure)

```
.
├── .github/workflows/playwright.yml   # Pipeline CI/CD
├── conftest.py                        # Fixture dùng chung (test data, mobile context, page object, storage state)
├── data/
│   └── test_data.json                 # Test data cho các test login
├── docs/                              # Ảnh chụp Allure report dùng trong README
├── pages/
│   ├── base_page.py                   # Các action dùng chung (click, fill, get_text, wait, ...)
│   ├── login_page.py                  # LoginPage (POM)
│   └── inventory_page.py              # InventoryPage (POM)
├── tests/
│   ├── test_login.py
│   ├── test_api.py
│   ├── test_mock_network.py
│   ├── test_complex_ui.py
│   ├── test_inventory_session.py
│   └── test_setup.py
└── requirements.txt
```

## Quyết định thiết kế (Design Decisions)

- **POM kèm `BasePage`.** Các page kế thừa action dùng chung (click, fill, get_text, wait), nên file test chỉ chứa luồng kiểm thử và assertion; locator của mỗi page được gom về một chỗ, dễ bảo trì khi UI thay đổi.
- **Locator ổn định.** Page Object ưu tiên thuộc tính `data-test` (ví dụ `[data-test='username']`) thay vì CSS class hoặc text.
- **Data-driven testing cho negative test case.** Các case login sai (sai password, sai username, để trống field) nằm trong `data/test_data.json` và đưa vào test qua `pytest.mark.parametrize`. Thêm case mới không cần sửa code.
- **Session reuse bằng storage state.** Login qua UI một lần rồi lưu lại; các test sau chạy khi đã authenticated, giảm thời gian chạy và bớt phụ thuộc vào luồng login.
- **Fixture dựa trên `browser` và `playwright` của `pytest-playwright`.** Theo comment trong `conftest.py`, cách này tránh xung đột asyncio event loop trên GitHub Actions.
- **Device emulation + dark mode.** UI test liên quan đến login chạy trên iPhone 14 Pro Max với `color_scheme="dark"`, nên kiểm tra được layout responsive thay vì chỉ desktop.
- **Tách lớp UI / API / network.** Test UI, test API và test mock request nằm ở các file riêng để dễ quản lý và chạy độc lập.

## Cài đặt (Setup)

```bash
git clone https://github.com/tmduyen1884/saucedemo_playwright_project.git
cd saucedemo_playwright_project

python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

## Chạy test (Running Tests)

```bash
# Chạy toàn bộ test suite
pytest tests/ -v

# Chạy một file
pytest tests/test_login.py -v

# Chạy ở chế độ headed (xem trình duyệt)
pytest tests/test_login.py --headed

# Chạy với cùng option như CI, kèm kết quả Allure
pytest tests/ -v --tracing=retain-on-failure --screenshot=only-on-failure --alluredir=allure-results
```

Các test gọi tới website public (saucedemo.com, jsonplaceholder.typicode.com, the-internet.herokuapp.com) nên cần có Internet.

## Allure Report

Cần cài [Allure command-line](https://allurereport.org/docs/install/) (không nằm trong `requirements.txt`).

```bash
# 1. Chạy test và sinh allure-results
pytest tests/ --alluredir=allure-results

# 2. Mở report trên trình duyệt
allure serve allure-results
```

Trang **Overview** (19 test case, pass 100%):

![Allure report overview](docs/allure-overview.png)

Trang **Suites** (test case nhóm theo file, kèm thời gian chạy):

![Allure suites](docs/allure-suites.png)

## CI/CD (GitHub Actions)

Workflow: `.github/workflows/playwright.yml`

- **Trigger:** push và pull request vào `main` / `master`, hoặc chạy tay (`workflow_dispatch`)
- **Runner:** `ubuntu-latest`, Python 3.11, bật cache pip, timeout 30 phút
- **Các bước:** checkout → cài dependency → `playwright install --with-deps chromium` → chạy `pytest tests/` kèm Allure results, trace và screenshot khi fail
- **Artifact (lưu 14 ngày):**
  - `allure-results`: luôn được upload
  - `failure-traces-and-screenshots` (`test-results/`): chỉ upload khi run bị fail

Workflow chỉ upload raw `allure-results`, chưa build hay publish HTML report. Cần tải artifact về và chạy `allure serve` ở máy local.
